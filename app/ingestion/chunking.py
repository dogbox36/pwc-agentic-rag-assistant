"""Split documents into overlapping chunks while preserving metadata."""

from __future__ import annotations

from typing import TypedDict

from app.config import CHUNK_OVERLAP, CHUNK_SIZE
from app.ingestion.load_docs import RawDocument


class Chunk(TypedDict):
    chunk_id: str
    doc_id: str
    title: str
    source_type: str
    section: str
    tags: list[str]
    content: str


def _detect_section(text: str) -> str:
    """Return the last markdown heading found before/in the chunk."""
    for line in reversed(text.split("\n")):
        stripped = line.strip()
        if stripped.startswith("#"):
            return stripped.lstrip("# ").strip()
    return "General"


def chunk_documents(
    docs: list[RawDocument],
    chunk_size: int = CHUNK_SIZE,
    chunk_overlap: int = CHUNK_OVERLAP,
) -> list[Chunk]:
    chunks: list[Chunk] = []
    for doc in docs:
        text = doc["content"]
        start = 0
        idx = 0
        while start < len(text):
            end = start + chunk_size
            snippet = text[start:end]
            section = _detect_section(text[: start + len(snippet)])
            chunks.append(
                Chunk(
                    chunk_id=f"{doc['doc_id']}_chunk_{idx}",
                    doc_id=doc["doc_id"],
                    title=doc["title"],
                    source_type=doc["source_type"],
                    section=section,
                    tags=doc["tags"],
                    content=snippet,
                )
            )
            idx += 1
            start += chunk_size - chunk_overlap
    return chunks
