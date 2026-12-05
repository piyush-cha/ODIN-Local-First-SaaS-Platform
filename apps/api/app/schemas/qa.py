"""Schemas for cited contract Q&A."""

import uuid

from pydantic import BaseModel, Field


class QuestionRequest(BaseModel):
    """User question scoped to a specific contract."""

    question: str = Field(min_length=3, max_length=2000)
    top_k: int = Field(default=5, ge=1, le=15)
    clause_reference: str | None = Field(default=None, max_length=120)


class CitationOut(BaseModel):
    """Exact document provenance supporting an answer."""

    chunk_id: uuid.UUID
    document_id: uuid.UUID
    page_number: int | None
    clause_reference: str | None
    section_title: str | None
    quote: str


class QuestionResponse(BaseModel):
    """Evidence-backed answer with citations and legal decision-support disclaimer."""

    answer: str
    grounded: bool
    citations: list[CitationOut] = Field(default_factory=list)
    disclaimer: str = (
        "ODIN provides AI-assisted contract decision support only and does not constitute legal advice."
    )
