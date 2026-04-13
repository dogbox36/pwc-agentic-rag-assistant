"""Streamlit UI for the AI Governance & Compliance Assistant.

Disclaimer: This is a prototype for internal decision support, NOT legal advice.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

# Ensure project root is on sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import streamlit as st

from app.config import LLM_MODE
from app.main import run_query

# ── Page config ───────────────────────────────────────────────────────
st.set_page_config(page_title="AI Governance Assistant", page_icon="🏛️", layout="wide")

st.title("🏛️ AI Governance & Compliance Assistant")
st.caption(
    "⚠️ **Prototype for internal decision support only — not legal advice.** "
    f"LLM mode: **{LLM_MODE}**"
)

# ── Sidebar ───────────────────────────────────────────────────────────
with st.sidebar:
    st.header("About")
    st.markdown(
        "This assistant answers questions about AI governance and compliance "
        "using an **Agentic RAG** workflow built with **LangGraph**.\n\n"
        "It supports:\n"
        "- Factual questions\n"
        "- Policy summaries\n"
        "- Gap analysis\n"
        "- Policy comparison\n"
    )
    st.divider()
    st.markdown("**Example queries:**")
    examples = [
        "Does this AI use case look high-risk under the EU AI Act?",
        "What documentation obligations apply to high-risk AI?",
        "Compare our internal AI policy with the governance checklist.",
        "What controls are missing for a credit-scoring AI system?",
        "Generate a remediation checklist for a hiring AI tool.",
    ]
    for ex in examples:
        if st.button(ex, key=ex, use_container_width=True):
            st.session_state["prefill"] = ex

# ── Main input ────────────────────────────────────────────────────────
prefill = st.session_state.pop("prefill", "")
query = st.text_area("Ask a question:", value=prefill, height=80, placeholder="e.g., What are the high-risk categories under the EU AI Act?")

if st.button("Submit", type="primary") and query.strip():
    with st.spinner("Running agentic workflow..."):
        result = run_query(query.strip())

    # ── Results layout ────────────────────────────────────────────────
    col_main, col_meta = st.columns([3, 1])

    with col_main:
        st.subheader("Answer")
        st.markdown(result.get("answer", ""))

        if result.get("citations"):
            st.subheader("Citations")
            for i, c in enumerate(result["citations"], 1):
                st.markdown(f"**[{i}]** {c}")

    with col_meta:
        st.metric("Confidence", f"{result.get('confidence', 0):.0%}")
        st.markdown(f"**Intent:** `{result.get('intent', '-')}`")
        st.markdown(f"**Route:** `{result.get('route_taken', '-')}`")

    # ── Expandable sections ───────────────────────────────────────────
    with st.expander("📄 Retrieved Documents", expanded=False):
        docs = result.get("retrieved_documents", [])
        if docs:
            for d in docs:
                st.markdown(f"**{d['title']}** — _{d['section']}_")
                st.code(d["content"][:500], language="text")
        else:
            st.info("No documents retrieved.")

    with st.expander("🔧 Tool Outputs", expanded=False):
        tool_outputs = result.get("tool_outputs", {})
        if tool_outputs:
            st.json(tool_outputs)
        else:
            st.info("No tools were invoked.")

    with st.expander("🔍 Reasoning Trace", expanded=False):
        for step in result.get("reasoning_trace", []):
            st.markdown(f"- {step}")

    with st.expander("⏱️ Timings", expanded=False):
        timings = result.get("timings", {})
        if timings:
            st.json(timings)
            total = sum(timings.values())
            st.markdown(f"**Total:** {total:.3f}s")
        else:
            st.info("No timing data.")
