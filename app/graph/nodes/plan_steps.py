"""Node: produce a structured execution plan based on classified intent."""

from __future__ import annotations

from app.graph.state import PlanResult, WorkflowState
from app.utils.timing import timed

_PLAN_MAP: dict[str, PlanResult] = {
    "factual_question": PlanResult(
        goal="Retrieve relevant documents and answer the factual question.",
        needs_retrieval=True,
        needs_gap_tool=False,
        needs_comparison_tool=False,
        output_style="summary",
    ),
    "policy_summary": PlanResult(
        goal="Retrieve and summarize the relevant policy content.",
        needs_retrieval=True,
        needs_gap_tool=False,
        needs_comparison_tool=False,
        output_style="summary",
    ),
    "gap_analysis": PlanResult(
        goal="Run gap analysis tool, optionally enrich with retrieval.",
        needs_retrieval=True,
        needs_gap_tool=True,
        needs_comparison_tool=False,
        output_style="checklist",
    ),
    "policy_comparison": PlanResult(
        goal="Retrieve policy sections and run comparison tool.",
        needs_retrieval=True,
        needs_gap_tool=False,
        needs_comparison_tool=True,
        output_style="comparison",
    ),
    "out_of_scope": PlanResult(
        goal="Return a polite out-of-scope response.",
        needs_retrieval=False,
        needs_gap_tool=False,
        needs_comparison_tool=False,
        output_style="summary",
    ),
}


def plan_steps(state: WorkflowState) -> WorkflowState:
    with timed("plan_steps", state.setdefault("timings", {})):
        intent = state.get("intent", "factual_question")
        plan = _PLAN_MAP.get(intent, _PLAN_MAP["factual_question"])
        state["plan"] = plan
        state.setdefault("reasoning_trace", []).append(
            f"Plan: retrieval={plan['needs_retrieval']}, gap={plan['needs_gap_tool']}, compare={plan['needs_comparison_tool']}"
        )
    return state
