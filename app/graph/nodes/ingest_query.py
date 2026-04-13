"""Node: ingest and normalize the user query."""

from __future__ import annotations

import re

from app.graph.state import WorkflowState
from app.utils.timing import timed


def ingest_query(state: WorkflowState) -> WorkflowState:
    with timed("ingest_query", state.setdefault("timings", {})):
        query = state["user_query"].strip()
        # Basic normalization: lowercase, collapse whitespace
        normalized = re.sub(r"\s+", " ", query.lower()).strip()
        state["normalized_query"] = normalized
        state.setdefault("reasoning_trace", []).append(f"Ingested query ({len(query)} chars)")
    return state
