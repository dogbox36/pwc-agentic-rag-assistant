"""Test intent classification and routing logic."""

from app.graph.nodes.classify_intent import _heuristic_classify


def test_factual_question():
    assert _heuristic_classify("what are the high-risk categories under the eu ai act?") == "factual_question"


def test_gap_analysis():
    assert _heuristic_classify("what controls are missing for this ai compliance gap?") == "gap_analysis"


def test_policy_comparison():
    assert _heuristic_classify("compare our internal ai policy with the eu ai act") == "policy_comparison"


def test_policy_summary():
    assert _heuristic_classify("summarize the ai governance policy") == "policy_summary"


def test_out_of_scope():
    assert _heuristic_classify("what is the weather today?") == "out_of_scope"
