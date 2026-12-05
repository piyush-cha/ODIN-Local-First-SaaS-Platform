"""Page-preserving text extraction for PDF, DOCX, and TXT contract documents."""

import io
import re
from dataclasses import dataclass

import fitz  # PyMuPDF
from docx import Document as DocxDocument


@dataclass(frozen=True)
class ParsedPage:
    """Extracted text for a single logical page of a document."""

    page_number: int
    text: str


def normalize_text(raw: str) -> str:
    """Normalize line endings, strip control chars, and collapse excess blank lines."""
    cleaned = raw.replace("\r\n", "\n").replace("\r", "\n")
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def parse_pdf(data: bytes) -> list[ParsedPage]:
    """Extract text page-by-page from a PDF using PyMuPDF."""
    pages: list[ParsedPage] = []
    with fitz.open(stream=data, filetype="pdf") as doc:
        for idx, page in enumerate(doc, start=1):
            text = normalize_text(page.get_text("text"))
            if text:
                pages.append(ParsedPage(page_number=idx, text=text))
    return pages


def parse_docx(data: bytes) -> list[ParsedPage]:
    """Extract paragraphs and tables from a DOCX file as a logical page stream."""
    doc = DocxDocument(io.BytesIO(data))
    parts: list[str] = []

    for para in doc.paragraphs:
        text = para.text.strip()
        if text:
            parts.append(text)

    for table in doc.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if cells:
                parts.append(" | ".join(cells))

    combined = normalize_text("\n".join(parts))
    return [ParsedPage(page_number=1, text=combined)] if combined else []


def parse_txt(data: bytes) -> list[ParsedPage]:
    """Extract UTF-8 plain text (with replacement for invalid bytes)."""
    text = normalize_text(data.decode("utf-8", errors="replace"))
    return [ParsedPage(page_number=1, text=text)] if text else []


def parse_document(extension: str, data: bytes) -> list[ParsedPage]:
    """Dispatch document bytes to the appropriate format parser."""
    ext = extension.lower()
    if ext == ".pdf":
        return parse_pdf(data)
    if ext == ".docx":
        return parse_docx(data)
    if ext == ".txt":
        return parse_txt(data)
    raise ValueError(f"Unsupported extension for parsing: {extension}")
