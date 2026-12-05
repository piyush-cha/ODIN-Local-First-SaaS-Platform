"""Tests for storage abstraction, file validation, parsing, and clause-aware chunking."""

from pathlib import Path

import fitz
import pytest

from app.ingestion.chunker import chunk_pages
from app.ingestion.parser import parse_document
from app.ingestion.validator import DocumentValidationError, validate_upload
from app.services.storage import LocalStorageBackend, sanitize_filename

SAMPLE_CONTRACT = (
    Path(__file__).resolve().parents[3] / "data" / "sample-contracts" / "sample_vendor_nda.txt"
)


def test_validate_upload_accepts_sample_txt() -> None:
    """Valid .txt contract passes validation and produces a 64-char SHA-256 hash."""
    data = SAMPLE_CONTRACT.read_bytes()
    result = validate_upload("sample_vendor_nda.txt", data)

    assert result.extension == ".txt"
    assert result.file_size_bytes == len(data)
    assert len(result.sha256_hash) == 64


def test_validate_upload_rejects_unsupported_extension() -> None:
    """Executable or unsupported extensions must be rejected."""
    with pytest.raises(DocumentValidationError, match="Unsupported file type"):
        validate_upload("malware.exe", b"MZ...")


def test_validate_upload_rejects_spoofed_pdf_magic_bytes() -> None:
    """A non-PDF payload disguised with .pdf extension must be rejected."""
    with pytest.raises(DocumentValidationError, match="not a valid PDF"):
        validate_upload("fake.pdf", b"not actually a pdf")


def test_parse_and_chunk_preserves_clause_provenance() -> None:
    """Clause-aware chunker preserves clause_reference, section_title, and page_number."""
    data = SAMPLE_CONTRACT.read_bytes()
    pages = parse_document(".txt", data)
    chunks = chunk_pages(pages, max_words=60, overlap_words=10)

    assert len(pages) == 1
    assert len(chunks) >= 5
    refs = {c.clause_reference for c in chunks}
    assert "2.1" in refs
    assert "5.1" in refs
    assert all(c.page_number == 1 for c in chunks)


def test_parse_pdf_preserves_page_numbers() -> None:
    """In-memory multi-page PDF preserves exact 1-indexed page numbers."""
    doc = fitz.open()
    page1 = doc.new_page()
    page1.insert_text((72, 72), "1.1 Scope\nVendor provides cloud analytics.")
    page2 = doc.new_page()
    page2.insert_text((72, 72), "2.1 Fees\nClient pays $5,000 per month.")
    pdf_bytes = doc.tobytes()
    doc.close()

    validated = validate_upload("contract.pdf", pdf_bytes)
    pages = parse_document(validated.extension, pdf_bytes)
    chunks = chunk_pages(pages)

    assert len(pages) == 2
    assert chunks[0].page_number == 1
    assert chunks[0].clause_reference == "1.1"
    assert chunks[1].page_number == 2
    assert chunks[1].clause_reference == "2.1"


@pytest.mark.anyio
async def test_local_storage_blocks_path_traversal(tmp_path: Path) -> None:
    """LocalStorageBackend must block keys attempting directory traversal."""
    storage = LocalStorageBackend(tmp_path)
    safe_name = sanitize_filename("../../secret.txt")
    assert safe_name == "secret.txt"

    await storage.save("org1/contract1/doc.txt", b"hello")
    assert await storage.exists("org1/contract1/doc.txt")
    assert await storage.read("org1/contract1/doc.txt") == b"hello"

    with pytest.raises(ValueError, match="Unsafe storage key"):
        await storage.save("../outside.txt", b"bad")
