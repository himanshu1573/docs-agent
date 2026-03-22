"""Run the Phase 2 agent against the 150-question benchmark dataset."""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from agent.core.rag_agent import RAGAgent
logger = logging.getLogger(__name__)

QUESTION_RE = re.compile(r"^### Q(?P<id>\d+): (?P<question>.+)$", re.MULTILINE)
FIELD_RE = re.compile(r"^- \*\*(?P<name>.+?)\*\*: (?P<value>.+)$", re.MULTILINE)


def configure_logging() -> None:
    """Configure module logging."""
    logging.basicConfig(
        level=os.environ.get("LOG_LEVEL", "INFO").upper(),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )


def load_benchmark_cases(benchmark_path: str) -> List[Dict[str, Any]]:
    """Parse benchmark questions from the consolidated markdown dataset."""
    content = Path(benchmark_path).read_text(encoding="utf-8")
    matches = list(QUESTION_RE.finditer(content))
    cases: List[Dict[str, Any]] = []

    for index, match in enumerate(matches):
        start = match.start()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(content)
        block = content[start:end].strip()
        field_matches = {m.group("name"): m.group("value") for m in FIELD_RE.finditer(block)}

        key_assertions_text = ""
        if "- **Key Assertions**:" in block and "- **Hallucination Traps**:" in block:
            key_assertions_text = block.split("- **Key Assertions**:", 1)[1].split(
                "- **Hallucination Traps**:",
                1,
            )[0]

        assertions = [
            line.strip()[2:].strip()
            for line in key_assertions_text.splitlines()
            if line.strip().startswith("- ")
        ]

        cases.append(
            {
                "id": int(match.group("id")),
                "question": match.group("question").strip(),
                "category": field_matches.get("Category", "unknown"),
                "difficulty": field_matches.get("Difficulty", "unknown"),
                "requires_tool_call": field_matches.get("Requires Tool Call", "unknown"),
                "source_files": field_matches.get("Source File(s)", ""),
                "ground_truth": field_matches.get("Ground Truth Answer", ""),
                "key_assertions": assertions,
                "hallucination_traps": field_matches.get("Hallucination Traps", ""),
            }
        )

    return cases


def score_assertions(answer: str, assertions: List[str]) -> float:
    """Compute a simple assertion hit ratio for quick benchmark reporting."""
    if not assertions:
        return 0.0
    lowered_answer = answer.lower()
    hits = sum(1 for assertion in assertions if assertion.lower() in lowered_answer)
    return hits / len(assertions)


async def run_benchmark(
    benchmark_path: str,
    limit: int | None = None,
    category: str | None = None,
) -> Dict[str, Any]:
    """Run the benchmark and return a structured result payload."""
    cases = load_benchmark_cases(benchmark_path)
    if category:
        cases = [case for case in cases if case["category"].lower() == category.lower()]
    if limit is not None:
        cases = cases[:limit]

    agent = RAGAgent()
    results: List[Dict[str, Any]] = []

    for case in cases:
        response, state = await agent.run_with_state(case["question"])
        assertion_recall = score_assertions(response.answer, case["key_assertions"])
        results.append(
            {
                "id": case["id"],
                "question": case["question"],
                "category": case["category"],
                "difficulty": case["difficulty"],
                "intent": response.intent,
                "assertion_recall": round(assertion_recall, 4),
                "confidence": response.confidence,
                "answer": response.answer,
                "ground_truth": case["ground_truth"],
                "key_assertions": case["key_assertions"],
                "hallucination_traps": case["hallucination_traps"],
                "sources": [source.model_dump() for source in response.sources],
                "retrieval_metadata": response.retrieval_metadata.model_dump(),
                "generation_metadata": response.generation_metadata.model_dump(),
                "context_blocks": state.context_blocks,
            }
        )

    average_assertion_recall = (
        sum(item["assertion_recall"] for item in results) / len(results)
        if results
        else 0.0
    )
    return {
        "total_questions": len(results),
        "average_assertion_recall": round(average_assertion_recall, 4),
        "results": results,
    }


def main() -> None:
    """CLI entrypoint for benchmark execution."""
    configure_logging()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--benchmark",
        default="validation-dataset/KUBEFLOW_BENCHMARK_FULL_DATASET.md",
        help="Path to the consolidated benchmark markdown file",
    )
    parser.add_argument("--limit", type=int, default=None, help="Optional case limit")
    parser.add_argument(
        "--category",
        default=None,
        help="Optional category filter matching the benchmark metadata",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Optional output path for the benchmark JSON",
    )
    args = parser.parse_args()

    payload = asyncio.run(
        run_benchmark(
            benchmark_path=args.benchmark,
            limit=args.limit,
            category=args.category,
        )
    )
    output_path = args.output or (
        f"agent/tests/results/benchmark_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"
    )
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    Path(output_path).write_text(json.dumps(payload, indent=2), encoding="utf-8")
    logger.info("Saved benchmark results to %s", output_path)
    logger.info(
        "Benchmark complete. total_questions=%d average_assertion_recall=%.4f",
        payload["total_questions"],
        payload["average_assertion_recall"],
    )


if __name__ == "__main__":
    main()
