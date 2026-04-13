"""Node: run non-retrieval tools (gap analysis, policy comparison)."""

from __future__ import annotations

from app.graph.state import WorkflowState
from app.tools.compare_policies_tool import compare_policies_tool
from app.tools.policy_gap_tool import policy_gap_tool
from app.utils.timing import timed


def run_non_retrieval_tool(state: WorkflowState) -> WorkflowState:
    with timed("run_non_retrieval_tool", state.setdefault("timings", {})):
        plan = state.get("plan", {})
        tool_outputs: dict = state.get("tool_outputs", {})
        context_texts = [d["content"] for d in state.get("retrieved_documents", [])]

        if plan.get("needs_gap_tool"):
            gap_result = policy_gap_tool(state["user_query"], context_texts=context_texts)
            tool_outputs["policy_gap"] = gap_result
            state.setdefault("reasoning_trace", []).append(
                f"Gap tool: {len(gap_result['missing_controls'])} missing controls, risk={gap_result['risk_level']}"
            )

        if plan.get("needs_comparison_tool"):
            # Use first two distinct documents for comparison
            docs = state.get("retrieved_documents", [])
            text_a = docs[0]["content"] if len(docs) > 0 else ""
            text_b = docs[1]["content"] if len(docs) > 1 else ""
            label_a = docs[0]["title"] if len(docs) > 0 else "Policy A"
            label_b = docs[1]["title"] if len(docs) > 1 else "Policy B"
            cmp_result = compare_policies_tool(text_a, text_b, label_a, label_b)
            tool_outputs["policy_comparison"] = cmp_result
            state.setdefault("reasoning_trace", []).append(
                f"Comparison tool: {len(cmp_result['common_points'])} common, {len(cmp_result['differences'])} differences"
            )

        state["tool_outputs"] = tool_outputs
    return state
