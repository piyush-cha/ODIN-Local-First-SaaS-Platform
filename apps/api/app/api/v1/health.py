"""Health-check endpoint for verifying API availability."""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.database.session import get_db

router = APIRouter(tags=["health"])


class HealthResponse(BaseModel):
    """Structured health-check payload."""

    status: str
    service: str
    version: str
    environment: str


class DatabaseHealthResponse(BaseModel):
    """Structured database readiness payload."""

    status: str
    database: str
    pgvector_enabled: bool


@router.get("/health", response_model=HealthResponse, summary="Service health check")
async def health_check(settings: Settings = Depends(get_settings)) -> HealthResponse:
    """Return basic service status and configuration metadata."""
    return HealthResponse(
        status="ok",
        service=settings.app_name,
        version=settings.app_version,
        environment=settings.app_env,
    )


@router.get("/health/db", response_model=DatabaseHealthResponse, summary="Database readiness check")
async def database_health_check(db: AsyncSession = Depends(get_db)) -> DatabaseHealthResponse:
    """Verify PostgreSQL connectivity and that the pgvector extension is active."""
    try:
        await db.execute(text("SELECT 1"))
        result = await db.execute(
            text("SELECT EXISTS (SELECT 1 FROM pg_extension WHERE extname = 'vector')")
        )
        pgvector_enabled = bool(result.scalar_one())
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database health check failed: {exc}",
        ) from exc

    return DatabaseHealthResponse(
        status="ok",
        database="connected",
        pgvector_enabled=pgvector_enabled,
    )
