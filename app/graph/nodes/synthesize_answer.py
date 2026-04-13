"""Node: synthesize a grounded final answer using LLM (or dummy).

Intent-aware synthesis:
- gap_analysis  → answer built primarily from structured tool output
- policy_comparison → answer built primarily from comparison tool output
- all others    → standard LLM synthesis from retrieved evidence
"""

from __future__ import annotations

import json
from typing import Any

from app.graph.state import WorkflowState
from app.llm.base import get_llm
from app.utils.timing import timed


# ── Intent-specific formatters ────────────────────────────────────────

def _format_gap_analysis(
    query: str,
    gap_output: dict[str, Any],
    citations: list[str],
) -> str:
    """Build a structured gap-analysis answer directly from tool output."""
    risk = gap_output.get("risk_level", "unknown")
    missing = gap_output.get("missing_controls", [])
    applicable = gap_output.get("applicable_controls", [])
    actions = gap_output.get("recommended_actions", [])

    parts: list[str] = []

    # 1. Risk assessment
    parts.append(f"**Risk assessment:** Based on the analysis, this use case has a "
                 f"**{risk}** compliance risk level "
                 f"({len(missing)} missing control(s) out of {len(missing) + len(applicable)} evaluated).")

    # 2. Missing controls
    if missing:
        parts.append("\n**Missing controls:**")
        for ctrl in missing:
            parts.append(f"- [{ctrl['id']}] {ctrl['control']}")

    # 3. Applicable (covered) controls
    if applicable:
        parts.append(f"\n**Controls already addressed** ({len(applicable)}):")
        for ctrl in applicable:
            parts.append(f"- [{ctrl['id']}] {ctrl['control']}")

    # 4. Recommended actions
    if actions:
        parts.append("\n**Recommended next actions (prioritised):**")
        for i, action in enumerate(actions, 1):
            parts.append(f"{i}. {action}")

    # 5. Citations
    if citations:
        parts.append("\n**Supporting references:**")
        for c in citations:
            parts.append(f"- {c}")

    return "\n".join(parts)


def _format_comparison(
    query: str,
    cmp_output: dict[str, Any],
    citations: list[str],
) -> str:
    """Build a structured comparison answer directly from tool output."""
    common = cmp_output.get("common_points", [])
    diffs = cmp_output.get("differences", [])
    missing_internal = cmp_output.get("missing_from_internal_policy", [])
    recs = cmp_output.get("recommendations", [])

    parts: list[str] = []

    if common:
        parts.append("**Common coverage areas:**")
        for t in common:
            parts.append(f"- {t}")

    if diffs:
        parts.append("\n**Differences / topics covered by only one policy:**")
        for t in diffs:
            parts.append(f"- {t}")

    if missing_internal:
        parts.append("\n**Gaps in the internal policy:**")
        for t in missing_internal:
            parts.append(f"- {t}")

    if recs:
        parts.append("\n**Recommendations:**")
        for i, r in enumerate(recs, 1):
            parts.append(f"{i}. {r}")

    if citations:
        parts.append("\n**Supporting references:**")
        for c in citations:
            parts.append(f"- {c}")

    return "\n".join(parts) if parts else "No meaningful comparison could be produced."


# ── Generic LLM synthesis ─────────────────────────────────────────────

def _llm_synthesis(state: WorkflowState) -> str:
    """Fallback: ask the LLM to synthesize from retrieved evidence and any tool output."""
    docs = state.get("retrieved_documents", [])
    context_block = "\n---\n".join(
        f"[{d['title']} / {d['section']}]\n{d['content']}" for d in docs[:5]
    )
    tool_block = ""
    for name, output in state.get("tool_outputs", {}).items():
        tool_block += f"\n\n### Tool: {name}\n{json.dumps(output, indent=2)}"

    prompt = (
        "You are an AI governance assistant. Synthesize a clear, grounded answer "
        "to the user's question using ONLY the provided evidence. Cite sources.\n\n"
        f"## User question\n{state['user_query']}\n\n"
        f"## Retrieved evidence\n{context_block}\n"
        f"{tool_block}\n\n"
        "## Instructions\n"
        "- Answer concisely\n"
        "- Reference document titles when citing\n"
        "- If evidence is insufficient, say so\n"
    )
    llm = get_llm()
    return llm.generate(prompt)


# ── Main node ─────────────────────────────────────────────────────────

def synthesize_answer(state: WorkflowState) -> WorkflowState:
    with timed("synthesize_answer", state.setdefault("timings", {})):
        intent = state.get("intent", "")
        tool_outputs = state.get("tool_outputs", {})
        citations = state.get("citations", [])

        if intent == "out_of_scope":
            state["answer"] = (
                "I'm sorry, this question appears to be outside my area of expertise. "
                "I can help with AI governance, compliance, and risk management topics."
            )
            state["confidence"] = 0.2
            state.setdefault("citations", [])
            state.setdefault("reasoning_trace", []).append("Out-of-scope fallback answer.")
            return state

        # Gap analysis: build answer from structured tool output
        if intent == "gap_analysis" and "policy_gap" in tool_outputs:
            answer = _format_gap_analysis(
                state["user_query"], tool_outputs["policy_gap"], citations,
            )
            state["answer"] = answer
            state["confidence"] = 0.80
            state.setdefault("reasoning_trace", []).append(
                "Answer built from structured gap-tool output + citations."
            )
            return state

        # Policy comparison: build answer from structured tool output
        if intent == "policy_comparison" and "policy_comparison" in tool_outputs:
            answer = _format_comparison(
                state["user_query"], tool_outputs["policy_comparison"], citations,
            )
            state["answer"] = answer
            state["confidence"] = 0.78
            state.setdefault("reasoning_trace", []).append(
                "Answer built from structured comparison-tool output + citations."
            )
            return state

        # Default: LLM-based synthesis for factual / summary intents
        docs = state.get("retrieved_documents", [])
        answer = _llm_synthesis(state)
        state["answer"] = answer
        state["confidence"] = 0.75 if docs else 0.35
        state.setdefault("reasoning_trace", []).append("Answer synthesized via LLM.")
    return state
