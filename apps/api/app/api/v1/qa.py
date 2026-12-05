"""Cited contract Q&A API endpoint."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import TenantContext, get_current_tenant
from app.database.session import get_db
from app.rag.embeddings import EmbeddingProvider, get_embedding_provider
from app.rag.retriever import HybridRetriever
from app.repositories.contracts import ContractRepository
from app.schemas.qa import QuestionRequest, QuestionResponse
from app.services.llm import LLMProvider, get_llm_provider
from app.services.qa_service import ContractQAService

router = APIRouter(prefix="/contracts", tags=["qa"])


@router.post("/{contract_id}/ask", response_model=QuestionResponse)
async def ask_contract_question(
    contract_id: uuid.UUID,
    payload: QuestionRequest,
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
    embedder: EmbeddingProvider = Depends(get_embedding_provider),
    llm: LLMProvider = Depends(get_llm_provider),
) -> QuestionResponse:
    """Answer a question about a contract using hybrid RAG and strict citations."""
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

    retriever = HybridRetriever(db=db, embedder=embedder)
    service = ContractQAService(db=db, retriever=retriever, llm=llm)
    return await service.answer_question(
        organization_id=tenant.organization_id,
        user_id=tenant.user_id,
        contract_id=contract_id,
        question=payload.question,
        top_k=payload.top_k,
        clause_reference=payload.clause_reference,
    )
