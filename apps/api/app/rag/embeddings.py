"""Embedding provider abstraction and local open-source FastEmbed implementation."""

import hashlib
import math
from abc import ABC, abstractmethod
from functools import lru_cache

from app.core.config import get_settings

EMBEDDING_DIMENSIONS = 384


class EmbeddingProvider(ABC):
    """Interface for generating dense vector embeddings from text."""

    @abstractmethod
    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """Embed a batch of document passages."""

    @abstractmethod
    def embed_query(self, text: str) -> list[float]:
        """Embed a single search query."""


class FastEmbedProvider(EmbeddingProvider):
    """CPU-friendly open-source embeddings via FastEmbed (ONNX Runtime)."""

    def __init__(self, model_name: str = "BAAI/bge-small-en-v1.5") -> None:
        self.model_name = model_name
        self._model = None

    def _get_model(self):
        if self._model is None:
            from fastembed import TextEmbedding

            self._model = TextEmbedding(model_name=self.model_name)
        return self._model

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        model = self._get_model()
        return [vec.tolist() for vec in model.embed(texts)]

    def embed_query(self, text: str) -> list[float]:
        model = self._get_model()
        vectors = list(model.query_embed(text))
        return vectors[0].tolist()


class DeterministicTestEmbeddingProvider(EmbeddingProvider):
    """Zero-download deterministic 384-dim embeddings for fast unit tests."""

    def _hash_to_unit_vector(self, text: str) -> list[float]:
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        raw = [((digest[i % len(digest)] / 255.0) * 2.0 - 1.0) for i in range(EMBEDDING_DIMENSIONS)]
        norm = math.sqrt(sum(v * v for v in raw)) or 1.0
        return [v / norm for v in raw]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._hash_to_unit_vector(t) for t in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._hash_to_unit_vector(text)


@lru_cache
def get_embedding_provider() -> EmbeddingProvider:
    """Return the configured embedding provider singleton."""
    settings = get_settings()
    return FastEmbedProvider(model_name=settings.embedding_model)
