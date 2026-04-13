"""Test policy_gap_tool and compare_policies_tool output schemas."""

from app.tools.compare_policies_tool import compare_policies_tool
from app.tools.policy_gap_tool import policy_gap_tool


def test_policy_gap_tool_schema():
    result = policy_gap_tool("A credit scoring AI system used for loan decisions")
    assert "applicable_controls" in result
    assert "missing_controls" in result
    assert "risk_level" in result
    assert result["risk_level"] in ("low", "medium", "high")
    assert "recommended_actions" in result
    assert isinstance(result["applicable_controls"], list)


def test_compare_policies_tool_schema():
    text_a = "This policy covers risk classification and bias assessment."
    text_b = "This policy covers incident response and vendor risk management."
    result = compare_policies_tool(text_a, text_b, "Internal", "External")
    assert "common_points" in result
    assert "differences" in result
    assert "missing_from_internal_policy" in result
    assert "recommendations" in result
