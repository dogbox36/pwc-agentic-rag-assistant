"""Rule-based policy gap analysis tool.

Takes a use-case description and returns a structured compliance gap checklist.
Uses keyword mapping and optionally retrieved evidence to identify gaps.
"""

from __future__ import annotations

from typing import Any

from rapidfuzz import fuzz

# Canonical control areas with keywords that indicate coverage
CONTROL_CATALOG: list[dict[str, Any]] = [
    {"id": "C01", "control": "Risk classification performed", "keywords": ["risk classification", "risk tier", "risk level", "risk category"]},
    {"id": "C02", "control": "AI use case registered in inventory", "keywords": ["use case register", "inventory", "use case catalog"]},
    {"id": "C03", "control": "Data governance and provenance documented", "keywords": ["data governance", "data provenance", "training data", "data quality"]},
    {"id": "C04", "control": "Bias and fairness assessment completed", "keywords": ["bias", "fairness", "equity", "discrimination"]},
    {"id": "C05", "control": "Explainability documentation provided", "keywords": ["explainability", "interpretability", "explainable", "transparency"]},
    {"id": "C06", "control": "Human oversight mechanism in place", "keywords": ["human oversight", "human-in-the-loop", "human review", "manual override"]},
    {"id": "C07", "control": "Incident response plan defined", "keywords": ["incident response", "incident management", "incident plan"]},
    {"id": "C08", "control": "Post-market monitoring established", "keywords": ["post-market monitoring", "production monitoring", "drift detection", "performance monitoring"]},
    {"id": "C09", "control": "Conformity assessment completed", "keywords": ["conformity assessment", "ce marking", "certification", "compliance assessment"]},
    {"id": "C10", "control": "Third-party / vendor risk assessed", "keywords": ["vendor risk", "third-party", "supplier", "procurement"]},
    {"id": "C11", "control": "Security and robustness testing performed", "keywords": ["security", "robustness", "adversarial", "penetration test"]},
    {"id": "C12", "control": "Regulatory reporting obligations mapped", "keywords": ["regulatory reporting", "authority notification", "serious incident"]},
]


def policy_gap_tool(use_case_description: str, context_texts: list[str] | None = None) -> dict[str, Any]:
    """Analyse a use-case description against the control catalog.

    Returns a structured gap report with applicable controls, missing controls,
    risk level, and recommended actions.
    """
    combined = use_case_description.lower()
    if context_texts:
        combined += " " + " ".join(t.lower() for t in context_texts)

    applicable: list[dict[str, str]] = []
    missing: list[dict[str, str]] = []

    for ctrl in CONTROL_CATALOG:
        best_score = max(fuzz.partial_ratio(kw, combined) for kw in ctrl["keywords"])
        entry = {"id": ctrl["id"], "control": ctrl["control"]}
        if best_score >= 60:
            applicable.append(entry)
        else:
            missing.append(entry)

    # Simple risk heuristic based on missing controls
    missing_ratio = len(missing) / len(CONTROL_CATALOG) if CONTROL_CATALOG else 0
    if missing_ratio > 0.5:
        risk_level = "high"
    elif missing_ratio > 0.25:
        risk_level = "medium"
    else:
        risk_level = "low"

    recommended_actions = [f"Address missing control: {m['control']}" for m in missing[:5]]
    if risk_level == "high":
        recommended_actions.insert(0, "Conduct a comprehensive compliance review before proceeding.")

    return {
        "applicable_controls": applicable,
        "missing_controls": missing,
        "risk_level": risk_level,
        "recommended_actions": recommended_actions,
    }
