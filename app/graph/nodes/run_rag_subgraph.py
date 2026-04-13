"""Node: invoke the modular RAG subgraph and merge results into main state."""

from __future__ import annotations

from app.graph.state import WorkflowState
from app.graph.subgraphs.rag_subgraph import run_rag
from app.utils.timing import timed


def run_rag_subgraph(state: WorkflowState) -> WorkflowState:
    with timed("run_rag_subgraph", state.setdefault("timings", {})):
        rag_out = run_rag(state["normalized_query"])
        state["retrieved_documents"] = rag_out["documents"]
        state["citations"] = rag_out["citations"]
        # Merge rag timings
        for k, v in rag_out.get("timings", {}).items():
            state["timings"][f"rag.{k}"] = v
        state.setdefault("reasoning_trace", []).append(
            f"RAG subgraph returned {len(rag_out['documents'])} docs"
        )
    return state
