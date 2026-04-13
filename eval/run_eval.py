"""Run evaluation over the 15-question eval set and save results."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.main import run_query
from eval.metrics import (
    answer_relevance,
    citation_presence,
    completion_success,
    retrieval_hit_rate,
    route_correctness,
)

EVAL_SET = Path(__file__).parent / "eval_set.json"
OUTPUT_PATH = Path(__file__).parent.parent / "artifacts" / "eval_results.json"


def main() -> None:
    with open(EVAL_SET, encoding="utf-8") as f:
        questions = json.load(f)

    results: list[dict] = []
    totals = {"answer_relevance": 0.0, "citation_presence": 0.0, "route_correctness": 0.0,
              "retrieval_hit_rate": 0.0, "completion_success": 0.0}

    for q in questions:
        print(f"[{q['id']}] {q['question'][:60]}...")
        state = run_query(q["question"])
        metrics = {
            "answer_relevance": answer_relevance(state["answer"], q["expected_keywords"]),
            "citation_presence": citation_presence(state.get("citations", [])),
            "route_correctness": route_correctness(state["intent"], q["expected_intent"]),
            "retrieval_hit_rate": retrieval_hit_rate(state.get("retrieved_documents", []), q["expected_keywords"]),
            "completion_success": completion_success(state["answer"]),
        }
        for k in totals:
            totals[k] += metrics[k]
        results.append({"id": q["id"], "question": q["question"], "intent": state["intent"],
                         "route": state["route_taken"], "confidence": state["confidence"],
                         "metrics": metrics})

    n = len(questions)
    summary = {k: round(v / n, 3) for k, v in totals.items()}
    output = {"summary": summary, "results": results}

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)

    print(f"\n=== Evaluation Summary (n={n}) ===")
    for k, v in summary.items():
        print(f"  {k}: {v:.3f}")
    print(f"\nResults saved to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
