"""Entry point: build vector store if needed, compile graph, run a query."""

from __future__ import annotations

import json
import sys

from app.graph.main_graph import compile_graph
from app.graph.state import WorkflowState
from app.ingestion.vectorstore import build_vectorstore


def run_query(query: str) -> WorkflowState:
    build_vectorstore()
    graph = compile_graph()
    initial_state = WorkflowState(
        user_query=query,
        normalized_query="",
        intent="",
        plan={},
        retrieved_documents=[],
        tool_outputs={},
        reasoning_trace=[],
        answer="",
        citations=[],
        confidence=0.0,
        route_taken="",
        timings={},
    )
    result = graph.invoke(initial_state)
    return result


def main() -> None:
    query = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "What are the high-risk categories under the EU AI Act?"
    result = run_query(query)
    print("\n=== Answer ===")
    print(result["answer"])
    print(f"\nIntent: {result['intent']}  |  Route: {result['route_taken']}  |  Confidence: {result['confidence']}")
    print(f"Citations: {result['citations']}")
    print(f"Timings: {json.dumps(result['timings'], indent=2)}")


if __name__ == "__main__":
    main()
