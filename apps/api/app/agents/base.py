"""Shared utilities for ODIN agents: untrusted context formatting and JSON parsing."""

import json
import re
from html import escape

from app.database.models import DocumentChunk

JSON_FENCE_RE = re.compile(r"```(?:json)?\s*(.*?)\s*```", re.DOTALL | re.IGNORECASE)


def format_chunks_for_agent(chunks: list[DocumentChunk]) -> str:
    """Wrap database chunks in untrusted XML tags for safe agent consumption."""
    blocks: list[str] = []
    for ch in chunks:
        page = ch.page_number if ch.page_number is not None else "unknown"
        clause = escape(ch.clause_reference or "unclassified")
        blocks.append(
            f'<untrusted_contract_excerpt chunk_id="{ch.id}" page="{page}" clause="{clause}">\n'
            f"{escape(ch.content)}\n"
            f"</untrusted_contract_excerpt>"
        )
    return "\n\n".join(blocks)


def extract_json_object(raw_text: str) -> dict:
    """Parse JSON from an LLM response, stripping optional markdown fences."""
    cleaned = raw_text.strip()
    match = JSON_FENCE_RE.search(cleaned)
    if match:
        cleaned = match.group(1).strip()
    return json.loads(cleaned)
