"""Simple heuristic evaluation metrics.

Limitations:
- answer_relevance uses keyword overlap, not semantic similarity.
- retrieval_hit_rate checks if any retrieved doc title/content matches expected keywords.
- These are proxy metrics suitable for a prototype, not production evaluation.
"""

from __future__ import annotations

from typing import Any


def answer_relevance(answer: str, expected_keywords: list[str]) -> float:
    """Fraction of expected keywords found in the answer (case-insensitive)."""
    if not expected_keywords:
        return 1.0
    answer_lower = answer.lower()
    hits = sum(1 for kw in expected_keywords if kw.lower() in answer_lower)
    return round(hits / len(expected_keywords), 2)


def citation_presence(citations: list[str]) -> float:
    return 1.0 if citations else 0.0


def route_correctness(actual_intent: str, expected_intent: str) -> float:
    return 1.0 if actual_intent == expected_intent else 0.0


def retrieval_hit_rate(retrieved_docs: list[dict[str, Any]], expected_keywords: list[str]) -> float:
    """Check whether at least one retrieved document contains any expected keyword."""
    if not expected_keywords or not retrieved_docs:
        return 0.0
    combined = " ".join(d.get("content", "") + " " + d.get("title", "") for d in retrieved_docs).lower()
    hits = sum(1 for kw in expected_keywords if kw.lower() in combined)
    return round(hits / len(expected_keywords), 2)


def completion_success(answer: str) -> float:
    return 1.0 if answer and len(answer.strip()) > 10 else 0.0
