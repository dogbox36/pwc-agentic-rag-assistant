"""Modular RAG subgraph with query_rewrite -> retrieve -> relevance_filter -> context_build -> grounded_generation."""

from __future__ import annotations

import time
from typing import Any, TypedDict

from app.graph.state import RetrievedDocument
from app.llm.base import get_llm
from app.tools.retrieval_tool import retrieval_tool


class RAGOutput(TypedDict):
    documents: list[RetrievedDocument]
    citations: list[str]
    generated_context: str
    timings: dict[str, float]


# ── Individual RAG steps ──────────────────────────────────────────────

def _query_rewrite(query: str, timings: dict[str, float]) -> str:
    t0 = time.perf_counter()
    llm = get_llm()
    rewritten = llm.generate(
        f"Rewrite the following user question for better document retrieval. "
        f"Return only the rewritten query, nothing else.\n\nQuery: {query}"
    )
    timings["query_rewrite"] = round(time.perf_counter() - t0, 4)
    return rewritten.strip() or query


def _retrieve(query: str, timings: dict[str, float]) -> list[RetrievedDocument]:
    t0 = time.perf_counter()
    docs = retrieval_tool(query, top_k=5)
    timings["retrieve"] = round(time.perf_counter() - t0, 4)
    return docs


def _relevance_filter(docs: list[RetrievedDocument], query: str, timings: dict[str, float]) -> list[RetrievedDocument]:
    """Simple keyword-overlap relevance filter."""
    t0 = time.perf_counter()
    query_tokens = set(query.lower().split())
    scored: list[tuple[float, RetrievedDocument]] = []
    for doc in docs:
        doc_tokens = set(doc["content"].lower().split())
        overlap = len(query_tokens & doc_tokens) / max(len(query_tokens), 1)
        scored.append((overlap, doc))
    scored.sort(key=lambda x: x[0], reverse=True)
    filtered = [d for score, d in scored if score > 0.05]  # very permissive
    timings["relevance_filter"] = round(time.perf_counter() - t0, 4)
    return filtered if filtered else docs[:3]  # fallback: keep top 3


def _context_build(docs: list[RetrievedDocument], timings: dict[str, float]) -> tuple[str, list[str]]:
    t0 = time.perf_counter()
    parts: list[str] = []
    citations: list[str] = []
    seen_titles: set[str] = set()
    for d in docs:
        parts.append(f"[{d['title']} — {d['section']}]\n{d['content']}")
        cite = f"{d['title']} — {d['section']}"
        if cite not in seen_titles:
            citations.append(cite)
            seen_titles.add(cite)
    context = "\n---\n".join(parts)
    timings["context_build"] = round(time.perf_counter() - t0, 4)
    return context, citations


def _grounded_generation(query: str, context: str, timings: dict[str, float]) -> str:
    t0 = time.perf_counter()
    llm = get_llm()
    answer = llm.generate(
        f"Answer the question using ONLY the context below. Cite document titles.\n\n"
        f"Context:\n{context}\n\nQuestion: {query}"
    )
    timings["grounded_generation"] = round(time.perf_counter() - t0, 4)
    return answer


# ── Public entry point ────────────────────────────────────────────────

def run_rag(query: str) -> RAGOutput:
    timings: dict[str, float] = {}
    rewritten = _query_rewrite(query, timings)
    docs = _retrieve(rewritten, timings)
    docs = _relevance_filter(docs, rewritten, timings)
    context, citations = _context_build(docs, timings)
    _ = _grounded_generation(query, context, timings)  # generation used in synthesize node
    return RAGOutput(documents=docs, citations=citations, generated_context=context, timings=timings)
