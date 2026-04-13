"""Strongly-typed workflow state for the agentic RAG pipeline."""

from __future__ import annotations

from typing import Any, TypedDict


class RetrievedDocument(TypedDict, total=False):
    doc_id: str
    title: str
    source_type: str
    section: str
    tags: list[str]
    content: str
    score: float


class PlanResult(TypedDict, total=False):
    goal: str
    needs_retrieval: bool
    needs_gap_tool: bool
    needs_comparison_tool: bool
    output_style: str  # "summary" | "checklist" | "comparison"


class WorkflowState(TypedDict, total=False):
    user_query: str
    normalized_query: str
    intent: str  # factual_question | policy_summary | gap_analysis | policy_comparison | out_of_scope
    plan: PlanResult
    retrieved_documents: list[RetrievedDocument]
    tool_outputs: dict[str, Any]
    reasoning_trace: list[str]
    answer: str
    citations: list[str]
    confidence: float
    route_taken: str
    timings: dict[str, float]
