"""Lightweight load test: 100 queries, measure latency and success rate."""

from __future__ import annotations

import json
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.main import run_query

OUTPUT_PATH = Path(__file__).parent.parent / "artifacts" / "load_test_results.json"

QUERIES = [
    "What are the high-risk categories under the EU AI Act?",
    "What penalties apply for non-compliance?",
    "Summarize the NIST AI RMF.",
    "What documentation obligations apply to high-risk AI systems?",
    "What are our internal policy risk tiers?",
    "Compare the internal policy with the EU AI Act.",
    "What controls are missing for a credit-scoring AI?",
    "Generate a gap analysis checklist for a hiring tool.",
    "What incident severity levels are defined?",
    "How does vendor risk assessment work?",
    "What is conformity assessment?",
    "Explain the GOVERN function of NIST AI RMF.",
    "Does a chatbot count as high-risk under the EU AI Act?",
    "Compare our incident response with EU reporting obligations.",
    "What remediation steps apply for missing bias assessment?",
    "What is the weather today?",
    "What are the trustworthiness characteristics in NIST?",
    "Summarize the model governance checklist.",
    "What are the pre-deployment review steps?",
    "How should we handle AI vendor contracts?",
]


def main() -> None:
    n = 100
    latencies: list[float] = []
    successes = 0
    route_counts: dict[str, int] = {}
    results_detail: list[dict] = []

    for i in range(n):
        query = random.choice(QUERIES)
        t0 = time.perf_counter()
        try:
            state = run_query(query)
            elapsed = time.perf_counter() - t0
            ok = bool(state.get("answer", "").strip())
            successes += int(ok)
            route = state.get("route_taken", "unknown")
            route_counts[route] = route_counts.get(route, 0) + 1
        except Exception as exc:
            elapsed = time.perf_counter() - t0
            ok = False
            route = "error"
        latencies.append(elapsed)
        results_detail.append({"i": i, "query": query, "latency": round(elapsed, 4), "success": ok, "route": route})
        print(f"[{i+1:3d}/{n}] {elapsed:.2f}s {'OK' if ok else 'FAIL'} | {route}")

    latencies_sorted = sorted(latencies)
    summary = {
        "total_queries": n,
        "success_rate": round(successes / n, 3),
        "avg_latency_s": round(sum(latencies) / n, 3),
        "p50_latency_s": round(latencies_sorted[n // 2], 3),
        "p95_latency_s": round(latencies_sorted[int(n * 0.95)], 3),
        "min_latency_s": round(latencies_sorted[0], 3),
        "max_latency_s": round(latencies_sorted[-1], 3),
        "route_counts": route_counts,
    }

    output = {"summary": summary, "details": results_detail}
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)

    print(f"\n=== Load Test Summary (n={n}) ===")
    for k, v in summary.items():
        print(f"  {k}: {v}")
    print(f"\nResults saved to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
