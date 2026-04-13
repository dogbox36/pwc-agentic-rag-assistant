"""Node: classify user intent via heuristic rules with optional LLM refinement."""

from __future__ import annotations

from rapidfuzz import fuzz

from app.graph.state import WorkflowState
from app.utils.timing import timed

# ── Intent patterns ───────────────────────────────────────────────────
#
# Each intent has "strong" signals (high-confidence indicators) and
# "weak" signals (ambiguous words that only count if no strong signal
# matches a different intent).

_INTENT_RULES: dict[str, dict[str, list[str]]] = {
    "policy_comparison": {
        "strong": ["compare", "comparison", "contrast", "versus", "vs",
                    "differ", "differences between", "align with",
                    "align", "overlap", "misalignment",
                    "cover that", "does not cover"],
        "weak":   [],
    },
    "gap_analysis": {
        "strong": ["gap", "gaps", "missing controls", "compliance gap",
                    "what controls", "what is missing", "remediation"],
        "weak":   ["checklist"],
    },
    "policy_summary": {
        "strong": ["summarize", "summary", "overview", "outline",
                    "key points", "what does the policy say",
                    "describe the policy"],
        "weak":   [],
    },
    "factual_question": {
        "strong": ["what is", "what are", "how does", "when does",
                    "who is", "define", "explain", "which",
                    "does this", "is this", "high-risk", "high risk",
                    "documentation obligations", "requirements",
                    "what penalties", "what severity"],
        "weak":   [],
    },
}

_SCOPE_KEYWORDS = [
    "ai act", "eu ai", "nist ai", "ai rmf", "governance", "compliance",
    "policy", "risk management", "vendor risk", "incident response",
    "checklist", "model governance", "ai system", "artificial intelligence",
    "regulation", "high-risk", "high risk", "ai use case",
    "conformity", "deployment", "bias", "fairness", "monitoring",
    "trustworthiness", "explainability", "transparency", "robustness",
    "pre-deployment", "post-market", "audit", "documentation",
    "controls", "remediation", "scoring ai", "hiring ai",
]

_STRONG_THRESHOLD = 75
_WEAK_THRESHOLD = 75


def _heuristic_classify(query: str) -> str:
    q = query.lower()

    # Scope gate
    in_scope = any(fuzz.partial_ratio(kw, q) >= 75 for kw in _SCOPE_KEYWORDS)
    if not in_scope:
        return "out_of_scope"

    # Score each intent: strong signals scored at face value, weak signals
    # only contribute if no OTHER intent has a strong match.
    strong_scores: dict[str, float] = {}
    weak_scores: dict[str, float] = {}

    for intent, rules in _INTENT_RULES.items():
        strong_scores[intent] = (
            max((fuzz.partial_ratio(kw, q) for kw in rules["strong"]), default=0.0)
        )
        weak_scores[intent] = (
            max((fuzz.partial_ratio(kw, q) for kw in rules["weak"]), default=0.0)
        )

    # Find the best strong score across ALL intents
    best_strong_intent = max(strong_scores, key=strong_scores.get)  # type: ignore[arg-type]
    best_strong_value = strong_scores[best_strong_intent]

    # Build effective scores: use strong where available; only fall back
    # to weak for an intent if no other intent has a strong match above threshold.
    effective: dict[str, float] = {}
    for intent in _INTENT_RULES:
        if strong_scores[intent] >= _STRONG_THRESHOLD:
            effective[intent] = strong_scores[intent]
        elif best_strong_value < _STRONG_THRESHOLD and weak_scores[intent] >= _WEAK_THRESHOLD:
            # No intent has a confident strong signal → allow weak signals
            effective[intent] = weak_scores[intent] * 0.8  # discount weak
        else:
            effective[intent] = strong_scores[intent]

    best = max(effective, key=effective.get)  # type: ignore[arg-type]
    if effective[best] < 50:
        return "factual_question"  # safe in-scope fallback
    return best


def classify_intent(state: WorkflowState) -> WorkflowState:
    with timed("classify_intent", state.setdefault("timings", {})):
        intent = _heuristic_classify(state["normalized_query"])
        state["intent"] = intent
        state.setdefault("reasoning_trace", []).append(f"Intent classified as '{intent}'")
    return state
