# AI Governance & Compliance Assistant

> **Prototype for internal decision support only — not legal advice.**

## Executive Summary

This project is an **Agentic RAG chatbot** that helps internal compliance teams answer questions about AI governance obligations. It combines a **LangGraph-based multi-node workflow** with a **modular RAG subgraph**, **structured compliance tools**, and a **Streamlit UI**.

The system classifies user intent, plans an execution strategy, retrieves relevant policy documents, optionally runs gap-analysis or policy-comparison tools, synthesizes a grounded answer with citations, and performs a self-check — all through an explicitly routed graph with 8 nodes.

**Key facts:**
- 8-node main graph + 5-step RAG subgraph (separate)
- 3 integrated tools (1 retrieval, 2 non-retrieval)
- 5 supported intents with conditional routing
- 6 curated governance documents as corpus
- Runs fully in dummy mode — zero external dependencies beyond `pip install`
- 15-question evaluation set with 5 metrics
- 100-query load test with latency profiling

**Tech stack:** Python 3.10+ · LangGraph · LangChain · ChromaDB · sentence-transformers · Streamlit · Ollama (optional)

---

## Table of Contents

1. [Problem & Why It Matters](#problem--why-it-matters)
2. [Why Agentic RAG](#why-agentic-rag)
3. [Architecture Overview](#architecture-overview)
4. [Tools](#tools)
5. [Local Model Choice](#local-model-choice)
6. [Data Ingestion](#data-ingestion)
7. [Evaluation](#evaluation)
8. [Load Test](#load-test)
9. [Installation & Running](#installation--running)
10. [Docker](#docker)
11. [UI Screenshots](#ui-screenshots)
12. [How This Satisfies the Assignment](#how-this-satisfies-the-assignment)
13. [Known Limitations](#known-limitations)
14. [Future Improvements](#future-improvements)

---

## Problem & Why It Matters

Organizations deploying AI systems face a growing web of regulations (EU AI Act, NIST AI RMF) and internal policy requirements. Compliance teams need quick, grounded answers about risk classification, documentation obligations, and governance gaps — without manually searching through dozens of policy documents.

**User need:** An internal assistant that can answer questions like:
- "Does this AI use case look high-risk under the EU AI Act?"
- "What documentation obligations apply?"
- "Which controls are missing from this internal policy?"
- "Compare our internal AI policy with the governance checklist."

This is realistic for a consulting or AI governance environment, where teams routinely assess use cases against overlapping regulatory and internal frameworks.

---

## Why Agentic RAG

Simple retrieval-augmented generation retrieves documents and generates an answer. This problem requires more:

- **Intent classification** — different question types need different processing paths (a gap analysis is not the same as a factual lookup)
- **Task decomposition** — gap analysis requires both document retrieval *and* structured tool execution
- **Tool usage** — policy comparison and gap analysis are structured computations, not just text generation
- **Self-verification** — answers must include citations and confidence signals

An agentic workflow with conditional routing, planning, and tool integration handles this naturally. A flat RAG pipeline cannot decide *whether* to run a tool or *which* path to take.

---

## Architecture Overview

```
User Query
    │
    ▼
┌──────────────┐
│ ingest_query  │   Normalize input
└──────┬───────┘
       ▼
┌────────────────┐
│ classify_intent │   Heuristic intent detection (5 classes)
└──────┬─────────┘
       ▼
┌─────────────┐
│ plan_steps   │   Structured execution plan
└──────┬──────┘
       ▼
┌─────────────┐
│ route_task   │   Conditional branching (4 routes)
└──────┬──────┘
       │
       ├── rag_only ───────────────────► RAG Subgraph ──────────────► synthesize_answer
       │
       ├── tool_then_rag ► run_non_retrieval_tool ► RAG Subgraph ──► synthesize_answer
       │
       ├── rag_then_tool ► RAG Subgraph ► run_non_retrieval_tool ──► synthesize_answer
       │
       └── out_of_scope ──────────────────────────────────────────► synthesize_answer
                                                                          │
                                                                          ▼
                                                                    ┌────────────┐
                                                                    │ self_check  │
                                                                    └─────────────┘
```

### Main Graph Nodes (8 nodes, not counting RAG subgraph)

| Node | File | Responsibility |
|------|------|---------------|
| `ingest_query` | `app/graph/nodes/ingest_query.py` | Normalize and clean user input |
| `classify_intent` | `app/graph/nodes/classify_intent.py` | Classify into 5 intents via keyword heuristics |
| `plan_steps` | `app/graph/nodes/plan_steps.py` | Produce structured plan (retrieval/tools needed) |
| `route_task` | `app/graph/nodes/route_task.py` | Set conditional route for downstream branching |
| `run_rag_subgraph` | `app/graph/nodes/run_rag_subgraph.py` | Invoke the modular RAG pipeline |
| `run_non_retrieval_tool` | `app/graph/nodes/run_non_retrieval_tool.py` | Run gap analysis or policy comparison |
| `synthesize_answer` | `app/graph/nodes/synthesize_answer.py` | Intent-aware answer synthesis: structured tool-output formatting for gap/comparison routes, LLM/fallback synthesis for factual/summary routes; citations included in all paths |
| `self_check` | `app/graph/nodes/self_check.py` | Verify citations, confidence, answer quality |

### Conditional Routing

| Intent | Route | Path |
|--------|-------|------|
| `factual_question` | `rag_only` | RAG subgraph → synthesize |
| `policy_summary` | `rag_only` | RAG subgraph → synthesize |
| `gap_analysis` | `tool_then_rag` | Gap tool → RAG subgraph → synthesize |
| `policy_comparison` | `rag_then_tool` | RAG subgraph → Compare tool → synthesize |
| `out_of_scope` | `out_of_scope` | Direct fallback → synthesize |

`tool_then_rag` runs the gap tool first (it works on the query text alone), then retrieves documents for citation context. `rag_then_tool` retrieves documents first so the comparison tool has actual policy texts to compare.

### RAG Subgraph (5 steps — separate module)

| Step | Description |
|------|-------------|
| `query_rewrite` | Reformulate query for better retrieval |
| `retrieve` | Vector search over ChromaDB |
| `relevance_filter` | Keyword-overlap filtering to prune weak results |
| `context_build` | Assemble context block with source metadata |
| `grounded_generation` | Generate answer grounded in retrieved evidence |

Implemented in `app/graph/subgraphs/rag_subgraph.py`.

### State Management

`app/graph/state.py` defines a strongly-typed `WorkflowState` (TypedDict) with 13 fields:

`user_query`, `normalized_query`, `intent`, `plan`, `retrieved_documents`, `tool_outputs`, `reasoning_trace`, `answer`, `citations`, `confidence`, `route_taken`, `timings`

Each node reads and writes to this shared state. Intermediate results are preserved for UI display and debugging.

---

## Tools

| Tool | Type | File | Description |
|------|------|------|-------------|
| `retrieval_tool` | RAG | `app/tools/retrieval_tool.py` | Vector search over ingested governance documents |
| `policy_gap_tool` | Non-retrieval | `app/tools/policy_gap_tool.py` | Rule-based compliance gap analysis against a 12-control catalog; returns structured JSON with applicable/missing controls, risk level, and recommended actions |
| `compare_policies_tool` | Non-retrieval | `app/tools/compare_policies_tool.py` | Compares two policy texts across 12 topic areas; returns common points, differences, and recommendations |

The gap and comparison tools use `rapidfuzz` for fuzzy keyword matching — deterministic, auditable, and appropriate for a compliance context where reproducibility matters.

---

## Local Model Choice

**Default: `qwen2.5:3b-instruct` via Ollama**

| Option | Pros | Cons |
|--------|------|------|
| `qwen2.5:3b-instruct` | Fast (~2-5s), runs on CPU | Lower quality outputs |
| `qwen2.5:7b-instruct` | Better quality | 2-3x slower, ~6GB RAM |
| Dummy mode | Zero dependencies, deterministic | Static responses, low answer_relevance |

The system is configured for **dummy mode by default** so the entire pipeline runs end-to-end without Ollama. Set `LLM_MODE=ollama` in `.env` to switch. The Ollama backend auto-falls back to dummy mode if the service is unreachable.

---

## Data Ingestion

Six curated markdown documents in `data/raw/`:

| Document | Content |
|----------|---------|
| `ai_act_overview.md` | EU AI Act risk tiers, obligations, penalties, timeline |
| `nist_ai_rmf_summary.md` | NIST AI RMF core functions and trustworthiness characteristics |
| `internal_ai_policy_sample.md` | Sample internal AI policy with governance structure and risk tiers |
| `vendor_risk_guideline.md` | Third-party AI vendor assessment criteria |
| `model_governance_checklist.md` | Lifecycle governance checklist (pre-dev through post-deployment) |
| `incident_response_for_ai_systems.md` | AI incident severity levels and response procedures |

**Pipeline:** Load markdown → chunk (512 chars, 64 overlap) → embed (`all-MiniLM-L6-v2`) → store in ChromaDB.

Each chunk preserves metadata: `doc_id`, `title`, `source_type`, `section`, `tags` — enabling citations that reference specific document sections.

Code: `app/ingestion/load_docs.py` → `chunking.py` → `embeddings.py` → `vectorstore.py`

---

## Evaluation

### Setup
15 questions in `eval/eval_set.json` across 3 categories:
- 5 factual retrieval (e.g., "What are the four risk levels defined by the EU AI Act?")
- 5 gap analysis (e.g., "What controls are missing for a credit-scoring AI system?")
- 5 policy comparison (e.g., "Compare our internal AI policy with the EU AI Act requirements.")

### Metrics

| Metric | What it measures | Implementation |
|--------|-----------------|----------------|
| `answer_relevance` | Fraction of expected keywords found in answer | Keyword overlap |
| `citation_presence` | Whether citations are present (1 or 0) | Boolean check |
| `route_correctness` | Whether classified intent matches expected | Exact match |
| `retrieval_hit_rate` | Expected keywords found in retrieved documents | Keyword overlap |
| `completion_success` | Whether a non-trivial answer was produced | Length check |

### Results (dummy LLM mode)

| Metric | Score |
|--------|-------|
| `answer_relevance` | 0.551 |
| `citation_presence` | 1.000 |
| `route_correctness` | 1.000 |
| `retrieval_hit_rate` | 0.512 |
| `completion_success` | 1.000 |

**Interpretation:** The pipeline completes 100% of queries and produces citations for every in-scope question. Route correctness is 100% — the heuristic classifier with strong/weak signal separation correctly identifies all 15 eval intents. Answer relevance (0.551) reflects that gap-analysis and comparison answers are built directly from structured tool output containing the expected control names and policy topics; the factual-question subset scores lower because dummy mode returns static text for LLM-synthesized answers. With a real LLM, that subset would improve. Retrieval hit rate (0.512) confirms the vector store returns relevant chunks for most queries.

### Metric Limitations
- Keyword-based metrics are proxies — they do not measure semantic correctness
- Dummy mode produces static answers, so `answer_relevance` is artificially low
- A production evaluation would use LLM-as-judge or human review

### Running
```bash
python eval/run_eval.py
# Output: artifacts/eval_results.json
```

---

## Load Test

100 queries drawn randomly from a pool of 20 representative questions covering all intent categories.

### Results (dummy LLM mode)

| Metric | Value |
|--------|-------|
| Success rate | 100% |
| Avg latency | 0.059s |
| P50 latency | 0.030s |
| P95 latency | 0.039s |
| Min latency | 0.012s |
| Max latency | 2.965s |

| Route | Count |
|-------|-------|
| `rag_only` | 58 |
| `tool_then_rag` | 15 |
| `rag_then_tool` | 18 |
| `out_of_scope` | 9 |

The max latency spike (~3s) occurs on the first query due to embedding model cold-start (loading `sentence-transformers` weights into memory). Subsequent queries are fast (<40ms in dummy mode). With a real LLM, expect 2-10s per query depending on model size.

### Bottleneck Analysis

**Main bottleneck:** Embedding computation during retrieval. Each query encodes text via `sentence-transformers`, which dominates latency on CPU. On the first call, model loading adds ~3s.

**Optimization suggestions:**
1. **Cache query embeddings** — Add an LRU cache on the embedding function to avoid recomputing for identical or near-identical queries
2. **Use ONNX-optimized embedding model** — `sentence-transformers` supports ONNX Runtime export, yielding ~2-3x speedup on CPU inference

### Running
```bash
python loadtest/load_test.py
# Output: artifacts/load_test_results.json
```

---

## Installation & Running

### Prerequisites
- Python 3.10+
- (Optional) [Ollama](https://ollama.ai) with `qwen2.5:3b-instruct`

### Local Setup

```bash
# 1. Enter project directory
cd PWC_feladat

# 2. Create and activate virtual environment
python -m venv venv
source venv/bin/activate        # Linux/Mac
# venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create environment config
cp .env.example .env

# 5. Build the vector store (embeds documents into ChromaDB)
python -c "from app.ingestion.vectorstore import build_vectorstore; build_vectorstore(force=True)"
```

### Run the Application
```bash
streamlit run app/ui/streamlit_app.py
# Opens at http://localhost:8501
```

### Run Tests
```bash
python -m pytest tests/ -v
```

### Run Evaluation
```bash
python eval/run_eval.py
```

### Run Load Test
```bash
python loadtest/load_test.py
```

### Run with Real LLM (optional)
```bash
# Terminal 1: start Ollama
ollama serve
ollama pull qwen2.5:3b-instruct

# Terminal 2: edit .env to set LLM_MODE=ollama, then
streamlit run app/ui/streamlit_app.py
```

---

## Docker

```bash
docker-compose up --build
# Access at http://localhost:8501
```

Default Docker mode is **dummy** (no Ollama needed). To use Ollama, uncomment the `ollama` service in `docker-compose.yml` and set `LLM_MODE=ollama` in the environment section.

**Note on file watching:** Streamlit's file watcher is disabled in Docker mode (`STREAMLIT_SERVER_FILE_WATCHER_TYPE=none` in the Dockerfile). The `sentence-transformers` dependency transitively installs `transformers`, which registers optional vision-model modules that attempt to import `torchvision` at introspection time. Streamlit's watcher triggers this introspection, producing noisy but harmless tracebacks. Disabling the watcher in the container keeps the runtime logs clean and stable without requiring `torchvision` as a dependency.

---

## UI Screenshots

The Streamlit UI displays the full agent workflow result. The following screenshots are recommended to capture before submission by running `streamlit run app/ui/streamlit_app.py` and querying each example:

**Recommended screenshots:**

1. **Factual query** — e.g., *"What are the high-risk categories under the EU AI Act?"*
   Shows: answer with citations, `rag_only` route, confidence score, retrieved documents in expandable section.

2. **Gap analysis query** — e.g., *"What controls are missing for a credit-scoring AI system?"*
   Shows: structured missing-controls list, risk level, recommended actions, `tool_then_rag` route, tool output JSON in expandable section.

3. **Policy comparison query** — e.g., *"Compare our internal AI policy with the model governance checklist."*
   Shows: common points, differences, recommendations, `rag_then_tool` route, comparison tool output.

4. **Out-of-scope query (optional)** — e.g., *"What is the weather today?"*
   Shows: graceful fallback message, `out_of_scope` route, low confidence score.

Each view also includes expandable panels for: retrieved documents, tool outputs (structured JSON), reasoning trace (step-by-step execution log), and timing breakdown per node.

---

## How This Satisfies the Assignment

| Assignment Requirement | Where It Is Implemented |
|----------------------|------------------------|
| Real problem, justified | This README: "Problem & Why It Matters" section |
| Why agentic RAG is beneficial | This README: "Why Agentic RAG" section |
| LangGraph workflow with ≥5 nodes | `app/graph/main_graph.py` — 8 nodes |
| Autonomous decision-making (conditional routing) | `app/graph/main_graph.py` — 3 conditional-edge functions, 4 routes |
| Task decomposition | `app/graph/nodes/plan_steps.py` — structured plan output |
| State management for intermediate results | `app/graph/state.py` — 13-field TypedDict |
| ≥2 tools, ≥1 non-retrieval | `app/tools/` — retrieval_tool + policy_gap_tool + compare_policies_tool |
| Dedicated modular RAG subgraph | `app/graph/subgraphs/rag_subgraph.py` — 5 steps, called from main graph |
| No paid APIs, open-source LLM | `app/llm/ollama_llm.py` (Ollama) + `app/llm/dummy_llm.py` (fallback) |
| Streamlit UI showing agent steps + RAG output | `app/ui/streamlit_app.py` — answer, citations, intent, route, docs, tools, trace, timings |
| Dockerfile | `Dockerfile` |
| docker-compose.yml | `docker-compose.yml` |
| 10-20 question evaluation set | `eval/eval_set.json` — 15 questions |
| Evaluation results | `eval/run_eval.py` + `artifacts/eval_results.json` + this README |
| Load test (50-200 queries) | `loadtest/load_test.py` — 100 queries |
| Latency metrics | `artifacts/load_test_results.json` + this README |
| Bottleneck identification | This README: "Bottleneck Analysis" section |
| 1-2 optimization suggestions | This README: embedding cache + ONNX export |
| Model trade-off discussion | This README: "Local Model Choice" section |
| Reproducibility | `.env.example`, `requirements.txt`, `Dockerfile`, `.gitignore` |

---

## Known Limitations

- **Heuristic intent classification** may misclassify edge-case queries; LLM refinement improves accuracy but adds latency
- **Small corpus** — 6 documents provide focused coverage but won't answer questions outside AI governance
- **Keyword-based relevance filter** is a simple proxy for reranking; a cross-encoder reranker would improve precision
- **Dummy mode answers are static** and don't reflect actual document content
- **No conversation memory** — each query is independent (no multi-turn)
- **Evaluation metrics are heuristic** — keyword overlap, not semantic evaluation or human judgement

---

## Future Improvements

- Add cross-encoder reranking (e.g., `ms-marco-MiniLM`) for higher retrieval precision
- Implement conversation memory for multi-turn follow-up interactions
- Add LLM-as-judge evaluation alongside heuristic metrics
- Support PDF ingestion for real regulatory documents
- Add ONNX-optimized embeddings for lower retrieval latency
- Implement streaming responses in the Streamlit UI
- Add authentication and audit logging for enterprise deployment
