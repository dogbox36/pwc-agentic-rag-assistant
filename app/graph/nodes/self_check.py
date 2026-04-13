"""Node: lightweight self-check on the generated answer."""

from __future__ import annotations

from app.graph.state import WorkflowState
from app.utils.timing import timed


def self_check(state: WorkflowState) -> WorkflowState:
    with timed("self_check", state.setdefault("timings", {})):
        issues: list[str] = []
        answer = state.get("answer", "")
        citations = state.get("citations", [])
        docs = state.get("retrieved_documents", [])
        confidence = state.get("confidence", 0.5)

        if not answer or len(answer.strip()) < 10:
            issues.append("Answer is empty or too short.")
            confidence = min(confidence, 0.1)

        if not citations and state.get("intent") != "out_of_scope":
            issues.append("No citations present.")
            confidence = max(confidence - 0.15, 0.0)

        if not docs and state.get("plan", {}).get("needs_retrieval"):
            issues.append("Retrieval was expected but no documents were returned.")
            confidence = max(confidence - 0.2, 0.0)

        if confidence < 0.3 and state.get("intent") != "out_of_scope":
            state["answer"] = (
                state["answer"]
                + "\n\n⚠️ Note: Confidence is low. The evidence available may be "
                "insufficient to fully answer this question."
            )

        state["confidence"] = round(confidence, 2)
        state.setdefault("reasoning_trace", []).append(
            f"Self-check: {len(issues)} issue(s), confidence={confidence}"
        )
    return state
