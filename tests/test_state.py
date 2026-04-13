"""Test state initialization and type structure."""

from app.graph.state import PlanResult, RetrievedDocument, WorkflowState


def test_workflow_state_initialization():
    state = WorkflowState(
        user_query="test",
        normalized_query="test",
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
    assert state["user_query"] == "test"
    assert isinstance(state["retrieved_documents"], list)
    assert isinstance(state["timings"], dict)


def test_plan_result_structure():
    plan = PlanResult(goal="test", needs_retrieval=True, needs_gap_tool=False,
                      needs_comparison_tool=False, output_style="summary")
    assert plan["needs_retrieval"] is True


def test_retrieved_document_structure():
    doc = RetrievedDocument(doc_id="d1", title="Test", source_type="md",
                            section="S1", tags=["a"], content="hello", score=0.9)
    assert doc["doc_id"] == "d1"
