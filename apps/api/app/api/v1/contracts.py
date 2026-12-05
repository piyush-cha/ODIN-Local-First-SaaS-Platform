"""Versioned REST API routes for contracts, document uploads, and chunk inspection."""

import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import TenantContext, get_current_tenant
from app.core.config import get_settings
from app.database.models import AuditLog
from app.database.session import get_db
from app.ingestion.validator import DocumentValidationError
from app.rag.embeddings import EmbeddingProvider, get_embedding_provider
from app.repositories.contracts import ContractRepository
from app.schemas.contracts import (
    ContractCreate,
    ContractDetailOut,
    ContractOut,
    DocumentChunkOut,
    DocumentOut,
)
from app.services.ingestion_service import IngestionService
from app.services.storage import LocalStorageBackend, StorageBackend

router = APIRouter(prefix="/contracts", tags=["contracts"])


def get_storage_backend() -> StorageBackend:
    """Provide the configured storage backend."""
    settings = get_settings()
    return LocalStorageBackend(settings.local_storage_path)


@router.post("", response_model=ContractOut, status_code=status.HTTP_201_CREATED)
async def create_contract(
    payload: ContractCreate,
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
) -> ContractOut:
    """Create a new contract scoped to the authenticated organization."""
    repo = ContractRepository(db)
    contract = await repo.create_contract(
        organization_id=tenant.organization_id,
        title=payload.title,
        contract_type=payload.contract_type,
        counterparty_name=payload.counterparty_name,
    )
    db.add(
        AuditLog(
            organization_id=tenant.organization_id,
            actor_user_id=tenant.user_id,
            actor_type="user",
            action="contract.created",
            resource_type="contract",
            resource_id=contract.id,
            details_json={"title": contract.title},
        )
    )
    await db.commit()
    await db.refresh(contract)
    return ContractOut.model_validate(contract)


@router.get("", response_model=list[ContractOut])
async def list_contracts(
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
) -> list[ContractOut]:
    """List all contracts belonging to the authenticated organization."""
    repo = ContractRepository(db)
    contracts = await repo.list_contracts(tenant.organization_id)
    return [ContractOut.model_validate(c) for c in contracts]


@router.get("/{contract_id}", response_model=ContractDetailOut)
async def get_contract(
    contract_id: uuid.UUID,
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
) -> ContractDetailOut:
    """Retrieve a contract and its uploaded documents (tenant-isolated)."""
    repo = ContractRepository(db)
    contract = await repo.get_contract(
        organization_id=tenant.organization_id,
        contract_id=contract_id,
        include_documents=True,
    )
    if contract is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contract not found.",
        )
    return ContractDetailOut.model_validate(contract)


@router.post(
    "/{contract_id}/documents",
    response_model=DocumentOut,
    status_code=status.HTTP_201_CREATED,
)
async def upload_contract_document(
    contract_id: uuid.UUID,
    file: UploadFile = File(...),
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
    storage: StorageBackend = Depends(get_storage_backend),
    embedder: EmbeddingProvider = Depends(get_embedding_provider),
) -> DocumentOut:
    """Upload, validate, parse, chunk, and embed a contract document."""
    repo = ContractRepository(db)
    contract = await repo.get_contract(
        organization_id=tenant.organization_id,
        contract_id=contract_id,
    )
    if contract is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contract not found.",
        )

    data = await file.read()
    service = IngestionService(db=db, storage=storage, embedder=embedder)
    try:
        doc = await service.ingest_document(
            organization_id=tenant.organization_id,
            user_id=tenant.user_id,
            contract_id=contract.id,
            filename=file.filename or "document",
            data=data,
        )
    except DocumentValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    return DocumentOut.model_validate(doc)


@router.get("/{contract_id}/chunks", response_model=list[DocumentChunkOut])
async def list_contract_chunks(
    contract_id: uuid.UUID,
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
) -> list[DocumentChunkOut]:
    """List parsed and indexed chunks for a contract with page/clause provenance."""
    repo = ContractRepository(db)
    contract = await repo.get_contract(
        organization_id=tenant.organization_id,
        contract_id=contract_id,
    )
    if contract is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contract not found.",
        )

    chunks = await repo.list_chunks(
        organization_id=tenant.organization_id,
        contract_id=contract_id,
    )
    return [DocumentChunkOut.model_validate(ch) for ch in chunks]
