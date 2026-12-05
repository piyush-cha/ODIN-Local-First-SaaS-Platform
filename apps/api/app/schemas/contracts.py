"""Pydantic request and response schemas for contracts, documents, and chunks."""

import uuid
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class ContractCreate(BaseModel):
    """Payload to create a new contract container."""

    title: str = Field(min_length=1, max_length=500)
    contract_type: str = Field(default="general", max_length=100)
    counterparty_name: str | None = Field(default=None, max_length=255)


class DocumentOut(BaseModel):
    """Uploaded document metadata and ingestion status."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    contract_id: uuid.UUID
    filename: str
    content_type: str
    file_size_bytes: int
    sha256_hash: str
    page_count: int | None
    ingestion_status: str
    ingestion_error: str | None
    created_at: datetime


class ContractOut(BaseModel):
    """Summary contract representation."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    organization_id: uuid.UUID
    title: str
    contract_type: str
    status: str
    counterparty_name: str | None
    effective_date: date | None
    expiration_date: date | None
    overall_risk_level: str | None
    created_at: datetime


class ContractDetailOut(ContractOut):
    """Contract detail including attached documents."""

    documents: list[DocumentOut] = Field(default_factory=list)


class DocumentChunkOut(BaseModel):
    """Ingested passage with page and clause provenance."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    document_id: uuid.UUID
    chunk_index: int
    page_number: int | None
    section_title: str | None
    clause_reference: str | None
    content: str
    token_count: int | None
