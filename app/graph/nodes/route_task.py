"""Node: set the route_taken field so downstream conditional edges can branch."""

from __future__ import annotations

from app.graph.state import WorkflowState
from app.utils.timing import timed


def route_task(state: WorkflowState) -> WorkflowState:
    with timed("route_task", state.setdefault("timings", {})):
        intent = state.get("intent", "factual_question")
        plan = state.get("plan", {})

        if intent == "out_of_scope":
            route = "out_of_scope"
        elif plan.get("needs_gap_tool"):
            route = "tool_then_rag"
        elif plan.get("needs_comparison_tool"):
            route = "rag_then_tool"
        else:
            route = "rag_only"

        state["route_taken"] = route
        state.setdefault("reasoning_trace", []).append(f"Route selected: {route}")
    return state


def get_route(state: WorkflowState) -> str:
    """Return the route string for LangGraph conditional edge."""
    return state.get("route_taken", "rag_only")
