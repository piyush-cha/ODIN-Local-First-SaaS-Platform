"""Storage abstraction supporting local disk now and S3-compatible object storage later."""

import re
from abc import ABC, abstractmethod
from pathlib import Path

SAFE_FILENAME_RE = re.compile(r"[^A-Za-z0-9._-]+")


def sanitize_filename(filename: str) -> str:
    """Strip directory components and unsafe characters from a user-supplied filename."""
    base = Path(filename).name
    cleaned = SAFE_FILENAME_RE.sub("_", base).strip("._")
    return cleaned or "document"


class StorageBackend(ABC):
    """Abstract interface for document binary storage."""

    @abstractmethod
    async def save(self, key: str, data: bytes) -> str:
        """Persist bytes under the given key and return the stored key."""

    @abstractmethod
    async def read(self, key: str) -> bytes:
        """Read and return raw bytes for the given key."""

    @abstractmethod
    async def delete(self, key: str) -> None:
        """Delete the object at the given key if it exists."""

    @abstractmethod
    async def exists(self, key: str) -> bool:
        """Return True if the key exists in storage."""


class LocalStorageBackend(StorageBackend):
    """Local filesystem storage rooted at a configured base directory."""

    def __init__(self, base_path: str | Path) -> None:
        self.base_path = Path(base_path).resolve()
        self.base_path.mkdir(parents=True, exist_ok=True)

    def _resolve_safe_path(self, key: str) -> Path:
        """Resolve key inside base_path and block path-traversal attempts."""
        candidate = (self.base_path / key).resolve()
        if not candidate.is_relative_to(self.base_path):
            raise ValueError(f"Unsafe storage key outside base directory: {key}")
        return candidate

    async def save(self, key: str, data: bytes) -> str:
        target = self._resolve_safe_path(key)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        return key

    async def read(self, key: str) -> bytes:
        target = self._resolve_safe_path(key)
        return target.read_bytes()

    async def delete(self, key: str) -> None:
        target = self._resolve_safe_path(key)
        if target.exists():
            target.unlink()

    async def exists(self, key: str) -> bool:
        target = self._resolve_safe_path(key)
        return target.exists()
