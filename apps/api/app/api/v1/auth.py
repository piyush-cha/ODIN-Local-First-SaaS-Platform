"""Authentication and organization onboarding endpoints."""

import re
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import TenantContext, get_current_tenant
from app.core.security import create_access_token, hash_password, verify_password
from app.database.models import AuditLog, Membership, Organization, User
from app.database.session import get_db
from app.schemas.auth import LoginRequest, MeResponse, RegisterRequest, TokenResponse

router = APIRouter(prefix="/auth", tags=["auth"])


def _slugify(name: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "org"
    return f"{base}-{uuid.uuid4().hex[:6]}"


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, db: AsyncSession = Depends(get_db)) -> TokenResponse:
    """Register a new user, create their organization, and return a scoped JWT."""
    existing = await db.execute(select(User).where(User.email == payload.email.lower()))
    if existing.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    org = Organization(name=payload.organization_name, slug=_slugify(payload.organization_name))
    user = User(
        email=payload.email.lower(),
        full_name=payload.full_name,
        hashed_password=hash_password(payload.password),
    )
    db.add_all([org, user])
    await db.flush()

    membership = Membership(organization_id=org.id, user_id=user.id, role="owner")
    audit = AuditLog(
        organization_id=org.id,
        actor_user_id=user.id,
        actor_type="user",
        action="auth.register",
        resource_type="organization",
        resource_id=org.id,
        details_json={"email": user.email},
    )
    db.add_all([membership, audit])
    await db.commit()

    token = create_access_token(
        subject=str(user.id),
        organization_id=str(org.id),
        role=membership.role,
    )
    return TokenResponse(
        access_token=token,
        user_id=user.id,
        organization_id=org.id,
        role=membership.role,
    )


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)) -> TokenResponse:
    """Authenticate user credentials and issue an organization-scoped JWT."""
    stmt = (
        select(User, Membership)
        .join(Membership, Membership.user_id == User.id)
        .where(User.email == payload.email.lower(), User.is_active.is_(True))
    )
    row = (await db.execute(stmt)).first()
    if row is None or not verify_password(payload.password, row[0].hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    user, membership = row
    token = create_access_token(
        subject=str(user.id),
        organization_id=str(membership.organization_id),
        role=membership.role,
    )
    return TokenResponse(
        access_token=token,
        user_id=user.id,
        organization_id=membership.organization_id,
        role=membership.role,
    )


@router.get("/me", response_model=MeResponse)
async def me(tenant: TenantContext = Depends(get_current_tenant)) -> MeResponse:
    """Return the authenticated user's identity and active organization."""
    return MeResponse(
        user_id=tenant.user_id,
        organization_id=tenant.organization_id,
        email=tenant.email,
        role=tenant.role,
    )
