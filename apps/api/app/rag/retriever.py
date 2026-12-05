"""Hybrid retrieval combining pgvector cosine similarity, PostgreSQL FTS, and RRF."""

import uuid
from dataclasses import dataclass

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models import DocumentChunk
from app.rag.embeddings import EmbeddingProvider


@dataclass(frozen=True)
class RetrievedChunk:
    """A retrieved document chunk with provenance and hybrid fusion score."""

    chunk_id: uuid.UUID
    document_id: uuid.UUID
    page_number: int | None
    section_title: str | None
    clause_reference: str | None
    content: str
    score: float


def reciprocal_rank_fusion(
    vector_ranked_ids: list[uuid.UUID],
    fts_ranked_ids: list[uuid.UUID],
    k: int = 60,
) -> dict[uuid.UUID, float]:
    """Combine two ranked ID lists using Reciprocal Rank Fusion (RRF)."""
    scores: dict[uuid.UUID, float] = {}
    for rank, chunk_id in enumerate(vector_ranked_ids, start=1):
        scores[chunk_id] = scores.get(chunk_id, 0.0) + 1.0 / (k + rank)
    for rank, chunk_id in enumerate(fts_ranked_ids, start=1):
        scores[chunk_id] = scores.get(chunk_id, 0.0) + 1.0 / (k + rank)
    return scores


class HybridRetriever:
    """Tenant-isolated hybrid retriever over PostgreSQL + pgvector."""

    def __init__(self, db: AsyncSession, embedder: EmbeddingProvider) -> None:
        self.db = db
        self.embedder = embedder

    async def retrieve(
        self,
        organization_id: uuid.UUID,
        contract_id: uuid.UUID,
        query: str,
        top_k: int = 5,
        clause_reference: str | None = None,
    ) -> list[RetrievedChunk]:
        """Run vector search + PostgreSQL FTS and merge results with RRF."""
        candidate_limit = max(top_k * 3, 15)
        query_vec = self.embedder.embed_query(query)

        base_filters = [
            DocumentChunk.organization_id == organization_id,
            DocumentChunk.contract_id == contract_id,
        ]
        if clause_reference:
            base_filters.append(DocumentChunk.clause_reference == clause_reference)

        # 1. Semantic vector search (cosine distance)
        vec_stmt = (
            select(DocumentChunk)
            .where(*base_filters, DocumentChunk.embedding.is_not(None))
            .order_by(DocumentChunk.embedding.cosine_distance(query_vec))
            .limit(candidate_limit)
        )
        vec_rows = list((await self.db.execute(vec_stmt)).scalars().all())

        # 2. PostgreSQL full-text search
        ts_query = func.websearch_to_tsquery("english", query)
        fts_stmt = (
            select(DocumentChunk)
            .where(*base_filters, DocumentChunk.content_tsv.op("@@")(ts_query))
            .order_by(func.ts_rank_cd(DocumentChunk.content_tsv, ts_query).desc())
            .limit(candidate_limit)
        )
        fts_rows = list((await self.db.execute(fts_stmt)).scalars().all())

        # Merge and score with RRF
        by_id: dict[uuid.UUID, DocumentChunk] = {c.id: c for c in vec_rows}
        for c in fts_rows:
            by_id.setdefault(c.id, c)

        if not by_id:
            return []

        rrf_scores = reciprocal_rank_fusion(
            [c.id for c in vec_rows],
            [c.id for c in fts_rows],
        )
        sorted_ids = sorted(rrf_scores, key=lambda cid: rrf_scores[cid], reverse=True)[:top_k]

        return [
            RetrievedChunk(
                chunk_id=by_id[cid].id,
                document_id=by_id[cid].document_id,
                page_number=by_id[cid].page_number,
                section_title=by_id[cid].section_title,
                clause_reference=by_id[cid].clause_reference,
                content=by_id[cid].content,
                score=rrf_scores[cid],
            )
            for cid in sorted_ids
        ]
