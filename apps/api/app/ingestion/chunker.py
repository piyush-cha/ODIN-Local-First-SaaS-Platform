"""Clause-aware segmentation and overlapping chunker preserving provenance."""

import re
from dataclasses import dataclass

from app.ingestion.parser import ParsedPage

# Matches common legal headings such as:
# "1. DEFINITIONS", "4.2 Payment Terms", "Section 5: Termination", "ARTICLE III - LIABILITY"
CLAUSE_HEADER_RE = re.compile(
    r"^(?P<ref>(?:ARTICLE|SECTION|CLAUSE)\s+[IVXLC\d]+(?:\.\d+)*|\d+(?:\.\d+)+)\s*[:.\-\s]+(?P<title>[A-Za-z][^\n]{1,120})$",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class DocumentChunkData:
    """Structured chunk ready for embedding and database persistence."""

    chunk_index: int
    page_number: int
    section_title: str | None
    clause_reference: str | None
    content: str
    token_count: int


def estimate_tokens(text: str) -> int:
    """Lightweight word-based token estimate (~1.3x words) without heavy tokenizer deps."""
    return max(1, int(len(text.split()) * 1.3))


def _split_with_overlap(words: list[str], max_words: int, overlap_words: int) -> list[str]:
    """Split a word list into bounded windows with overlap."""
    if len(words) <= max_words:
        return [" ".join(words)]

    step = max(1, max_words - overlap_words)
    windows: list[str] = []
    for start in range(0, len(words), step):
        slice_words = words[start : start + max_words]
        windows.append(" ".join(slice_words))
        if start + max_words >= len(words):
            break
    return windows


def chunk_pages(
    pages: list[ParsedPage],
    max_words: int = 280,
    overlap_words: int = 40,
) -> list[DocumentChunkData]:
    """Segment parsed pages into clause-aware chunks with page and clause provenance."""
    chunks: list[DocumentChunkData] = []
    current_ref: str | None = None
    current_title: str | None = None
    chunk_idx = 0

    for page in pages:
        lines = page.text.split("\n")
        buffer: list[str] = []

        def flush_buffer() -> None:
            nonlocal chunk_idx
            text = "\n".join(buffer).strip()
            buffer.clear()
            if not text:
                return
            words = text.split()
            for segment in _split_with_overlap(words, max_words=max_words, overlap_words=overlap_words):
                chunks.append(
                    DocumentChunkData(
                        chunk_index=chunk_idx,
                        page_number=page.page_number,
                        section_title=current_title,
                        clause_reference=current_ref,
                        content=segment,
                        token_count=estimate_tokens(segment),
                    )
                )
                chunk_idx += 1

        for line in lines:
            stripped = line.strip()
            match = CLAUSE_HEADER_RE.match(stripped)
            if match:
                flush_buffer()
                current_ref = match.group("ref").strip()
                current_title = match.group("title").strip()
                buffer.append(stripped)
            else:
                buffer.append(line)

        flush_buffer()

    return chunks
