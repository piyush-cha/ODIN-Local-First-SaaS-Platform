"""End-to-end document ingestion service: validate, store, parse, chunk, embed, persist."""

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models import AuditLog, Document, DocumentChunk
from app.ingestion.chunker import chunk_pages
from app.ingestion.parser import parse_document
from app.ingestion.validator import validate_upload
from app.rag.embeddings import EmbeddingProvider
from app.repositories.contracts import ContractRepository
from app.services.storage import StorageBackend, sanitize_filename


class IngestionService:
    """Coordinates document ingestion and provenance-preserving vector indexing."""

    def __init__(
        self,
        db: AsyncSession,
        storage: StorageBackend,
        embedder: EmbeddingProvider,
    ) -> None:
        self.db = db
        self.storage = storage
        self.embedder = embedder
        self.repo = ContractRepository(db)

    async def ingest_document(
        self,
        organization_id: uuid.UUID,
        user_id: uuid.UUID,
        contract_id: uuid.UUID,
        filename: str,
        data: bytes,
    ) -> Document:
        """Validate, store, parse, chunk, embed, and persist an uploaded contract file."""
        validated = validate_upload(filename=filename, data=data)
        safe_name = sanitize_filename(validated.filename)
        storage_key = f"{organization_id}/{contract_id}/{uuid.uuid4().hex}_{safe_name}"

        await self.storage.save(storage_key, data)

        doc = await self.repo.create_document(
            organization_id=organization_id,
            contract_id=contract_id,
            filename=validated.filename,
            content_type=validated.content_type,
            file_size_bytes=validated.file_size_bytes,
            sha256_hash=validated.sha256_hash,
            storage_key=storage_key,
        )

        try:
            pages = parse_document(validated.extension, data)
            chunks = chunk_pages(pages)
            vectors = self.embedder.embed_documents([c.content for c in chunks])

            for chunk, vector in zip(chunks, vectors, strict=True):
                self.db.add(
                    DocumentChunk(
                        organization_id=organization_id,
                        contract_id=contract_id,
                        document_id=doc.id,
                        chunk_index=chunk.chunk_index,
                        page_number=chunk.page_number,
                        section_title=chunk.section_title,
                        clause_reference=chunk.clause_reference,
                        content=chunk.content,
                        token_count=chunk.token_count,
                        embedding=vector,
                    )
                )

            doc.page_count = len(pages)
            doc.ingestion_status = "completed"
            self.db.add(
                AuditLog(
                    organization_id=organization_id,
                    actor_user_id=user_id,
                    actor_type="user",
                    action="document.ingested",
                    resource_type="document",
                    resource_id=doc.id,
                    details_json={
                        "contract_id": str(contract_id),
                        "filename": doc.filename,
                        "page_count": doc.page_count,
                        "chunk_count": len(chunks),
                    },
                )
            )
            await self.db.commit()
            await self.db.refresh(doc)
            return doc
        except Exception as exc:
            doc.ingestion_status = "failed"
            doc.ingestion_error = str(exc)
            await self.db.commit()
            await self.db.refresh(doc)
            raise
