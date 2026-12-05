"""File validation and SHA-256 fingerprinting for uploaded contracts."""

import hashlib
from dataclasses import dataclass
from pathlib import Path

ALLOWED_EXTENSIONS: dict[str, str] = {
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".txt": "text/plain",
}

MAX_FILE_SIZE_BYTES = 25 * 1024 * 1024  # 25 MB


class DocumentValidationError(ValueError):
    """Raised when an uploaded contract file fails security or format checks."""


@dataclass(frozen=True)
class ValidatedDocument:
    """Validated file metadata and integrity hash."""

    filename: str
    extension: str
    content_type: str
    file_size_bytes: int
    sha256_hash: str


def validate_upload(
    filename: str,
    data: bytes,
    max_size_bytes: int = MAX_FILE_SIZE_BYTES,
) -> ValidatedDocument:
    """Validate file extension, non-empty size, magic bytes, and compute SHA-256."""
    if not filename:
        raise DocumentValidationError("Filename must not be empty.")

    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        allowed = ", ".join(sorted(ALLOWED_EXTENSIONS))
        raise DocumentValidationError(
            f"Unsupported file type '{ext}'. Allowed extensions: {allowed}"
        )

    size = len(data)
    if size == 0:
        raise DocumentValidationError("Uploaded file is empty.")
    if size > max_size_bytes:
        raise DocumentValidationError(
            f"File size ({size} bytes) exceeds limit ({max_size_bytes} bytes)."
        )

    # Basic magic-byte verification for binary formats
    if ext == ".pdf" and not data.startswith(b"%PDF"):
        raise DocumentValidationError("File extension is .pdf but header is not a valid PDF.")
    if ext == ".docx" and not data.startswith(b"PK"):
        raise DocumentValidationError("File extension is .docx but header is not a valid ZIP/DOCX.")

    sha256 = hashlib.sha256(data).hexdigest()
    return ValidatedDocument(
        filename=Path(filename).name,
        extension=ext,
        content_type=ALLOWED_EXTENSIONS[ext],
        file_size_bytes=size,
        sha256_hash=sha256,
    )
