"""Output formatting helpers."""

from __future__ import annotations


def format_citations(citations: list[str]) -> str:
    if not citations:
        return ""
    lines = [f"[{i+1}] {c}" for i, c in enumerate(citations)]
    return "\n".join(lines)


def truncate(text: str, max_len: int = 300) -> str:
    if len(text) <= max_len:
        return text
    return text[:max_len] + "..."
