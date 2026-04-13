"""Main agentic workflow graph built with LangGraph.

Nodes (8): ingest_query, classify_intent, plan_steps, route_task,
           run_rag_subgraph, run_non_retrieval_tool, synthesize_answer, self_check

Conditional routing branches on route_taken:
  - rag_only        -> RAG subgraph -> synthesize
  - tool_then_rag   -> non-retrieval tool -> RAG subgraph -> synthesize
  - rag_then_tool   -> RAG subgraph -> non-retrieval tool -> synthesize
  - out_of_scope    -> synthesize (fallback)
"""

from __future__ import annotations

from langgraph.graph import END, StateGraph

from app.graph.nodes.classify_intent import classify_intent
from app.graph.nodes.ingest_query import ingest_query
from app.graph.nodes.plan_steps import plan_steps
from app.graph.nodes.route_task import get_route, route_task
from app.graph.nodes.run_non_retrieval_tool import run_non_retrieval_tool
from app.graph.nodes.run_rag_subgraph import run_rag_subgraph
from app.graph.nodes.self_check import self_check
from app.graph.nodes.synthesize_answer import synthesize_answer
from app.graph.state import WorkflowState


def _after_rag(state: WorkflowState) -> str:
    """After RAG, decide: run comparison tool (rag_then_tool path) or synthesize."""
    route = state.get("route_taken", "")
    if route == "rag_then_tool" and "policy_comparison" not in state.get("tool_outputs", {}):
        return "run_non_retrieval_tool"
    return "synthesize_answer"


def _after_tool(state: WorkflowState) -> str:
    """After tool, decide: run RAG next (tool_then_rag) or synthesize (rag_then_tool)."""
    route = state.get("route_taken", "")
    if route == "tool_then_rag":
        return "run_rag_subgraph"
    # rag_then_tool: RAG already ran, go to synthesis
    return "synthesize_answer"


def build_graph() -> StateGraph:
    g = StateGraph(WorkflowState)

    # Add nodes
    g.add_node("ingest_query", ingest_query)
    g.add_node("classify_intent", classify_intent)
    g.add_node("plan_steps", plan_steps)
    g.add_node("route_task", route_task)
    g.add_node("run_rag_subgraph", run_rag_subgraph)
    g.add_node("run_non_retrieval_tool", run_non_retrieval_tool)
    g.add_node("synthesize_answer", synthesize_answer)
    g.add_node("self_check", self_check)

    # Linear start
    g.set_entry_point("ingest_query")
    g.add_edge("ingest_query", "classify_intent")
    g.add_edge("classify_intent", "plan_steps")
    g.add_edge("plan_steps", "route_task")

    # Conditional branching after route_task
    g.add_conditional_edges(
        "route_task",
        get_route,
        {
            "rag_only": "run_rag_subgraph",
            "tool_then_rag": "run_non_retrieval_tool",
            "rag_then_tool": "run_rag_subgraph",
            "out_of_scope": "synthesize_answer",
        },
    )

    # After tool: go to RAG (tool_then_rag) or synthesize (rag_then_tool)
    g.add_conditional_edges(
        "run_non_retrieval_tool",
        _after_tool,
        {
            "run_rag_subgraph": "run_rag_subgraph",
            "synthesize_answer": "synthesize_answer",
        },
    )

    # After RAG: go to tool (rag_then_tool) or synthesize (rag_only / tool_then_rag)
    g.add_conditional_edges(
        "run_rag_subgraph",
        _after_rag,
        {
            "run_non_retrieval_tool": "run_non_retrieval_tool",
            "synthesize_answer": "synthesize_answer",
        },
    )

    # After synthesis, always self-check
    g.add_edge("synthesize_answer", "self_check")
    g.add_edge("self_check", END)

    return g


def compile_graph():
    return build_graph().compile()
