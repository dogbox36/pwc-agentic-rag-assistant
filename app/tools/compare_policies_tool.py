"""Compare two policy texts and surface overlaps, gaps, and recommendations."""

from __future__ import annotations

from typing import Any

from rapidfuzz import fuzz

# Canonical topic areas to check for in both policies
_TOPICS = [
    "risk classification",
    "data governance",
    "bias and fairness",
    "transparency and explainability",
    "human oversight",
    "incident response",
    "post-market monitoring",
    "security and robustness",
    "conformity assessment",
    "vendor and third-party risk",
    "training and awareness",
    "regulatory reporting",
]


def compare_policies_tool(text_a: str, text_b: str, label_a: str = "Policy A", label_b: str = "Policy B") -> dict[str, Any]:
    """Compare two policy texts and return structured overlap/gap analysis."""
    a_lower = text_a.lower()
    b_lower = text_b.lower()

    common: list[str] = []
    only_a: list[str] = []
    only_b: list[str] = []

    for topic in _TOPICS:
        in_a = fuzz.partial_ratio(topic, a_lower) >= 55
        in_b = fuzz.partial_ratio(topic, b_lower) >= 55
        if in_a and in_b:
            common.append(topic)
        elif in_a:
            only_a.append(topic)
        elif in_b:
            only_b.append(topic)

    recommendations: list[str] = []
    for t in only_b:
        recommendations.append(f"{label_a} should add coverage for: {t}")
    for t in only_a:
        recommendations.append(f"{label_b} should add coverage for: {t}")
    if not recommendations:
        recommendations.append("Both policies appear well-aligned on the checked topics.")

    return {
        "common_points": common,
        "differences": only_a + only_b,
        "missing_from_internal_policy": only_b,
        "recommendations": recommendations,
    }
