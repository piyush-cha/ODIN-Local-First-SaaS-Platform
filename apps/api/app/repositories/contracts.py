"""Tenant-scoped repository for contracts, documents, and chunks."""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database.models import Contract, Document, DocumentChunk


class ContractRepository:
    """Data-access layer enforcing organization_id filtering on every query."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create_contract(
        self,
        organization_id: uuid.UUID,
        title: str,
        contract_type: str = "general",
        counterparty_name: str | None = None,
    ) -> Contract:
        contract = Contract(
            organization_id=organization_id,
            title=title,
            contract_type=contract_type,
            counterparty_name=counterparty_name,
        )
        self.db.add(contract)
        await self.db.flush()
        return contract

    async def list_contracts(self, organization_id: uuid.UUID) -> list[Contract]:
        stmt = (
            select(Contract)
            .where(Contract.organization_id == organization_id)
            .order_by(Contract.created_at.desc())
        )
        return list((await self.db.execute(stmt)).scalars().all())

    async def get_contract(
        self,
        organization_id: uuid.UUID,
        contract_id: uuid.UUID,
        include_documents: bool = False,
    ) -> Contract | None:
        stmt = select(Contract).where(
            Contract.id == contract_id,
            Contract.organization_id == organization_id,
        )
        if include_documents:
            stmt = stmt.options(selectinload(Contract.documents))
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def create_document(
        self,
        organization_id: uuid.UUID,
        contract_id: uuid.UUID,
        filename: str,
        content_type: str,
        file_size_bytes: int,
        sha256_hash: str,
        storage_key: str,
    ) -> Document:
        doc = Document(
            organization_id=organization_id,
            contract_id=contract_id,
            filename=filename,
            content_type=content_type,
            file_size_bytes=file_size_bytes,
            sha256_hash=sha256_hash,
            storage_key=storage_key,
            ingestion_status="processing",
        )
        self.db.add(doc)
        await self.db.flush()
        return doc

    async def list_chunks(
        self,
        organization_id: uuid.UUID,
        contract_id: uuid.UUID,
    ) -> list[DocumentChunk]:
        stmt = (
            select(DocumentChunk)
            .where(
                DocumentChunk.organization_id == organization_id,
                DocumentChunk.contract_id == contract_id,
            )
            .order_by(DocumentChunk.document_id, DocumentChunk.chunk_index)
        )
        return list((await self.db.execute(stmt)).scalars().all())
