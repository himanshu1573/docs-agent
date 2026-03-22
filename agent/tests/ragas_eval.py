"""Run RAGAS evaluation against the benchmark dataset."""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from agent.core.rag_agent import RAGAgent
from agent.tests.run_benchmark import load_benchmark_cases

logger = logging.getLogger(__name__)


def configure_logging() -> None:
    """Configure module logging."""
    logging.basicConfig(
        level=os.environ.get("LOG_LEVEL", "INFO").upper(),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )


async def build_eval_dataset(
    benchmark_path: str,
    limit: int | None = None,
) -> List[Dict[str, Any]]:
    """Generate evaluation rows by running the full RAG pipeline."""
    cases = load_benchmark_cases(benchmark_path)
    if limit is not None:
        cases = cases[:limit]

    agent = RAGAgent()
    rows: List[Dict[str, Any]] = []

    for case in cases:
        response, state = await agent.run_with_state(case["question"])
        rows.append(
            {
                "question": case["question"],
                "ground_truth": case["ground_truth"],
                "answer": response.answer,
                "contexts": state.context_blocks,
                "category": case["category"],
            }
        )

    return rows


def build_ragas_llm():
    """Create an OpenAI-compatible LLM wrapper targeting Groq."""
    from langchain_openai import ChatOpenAI

    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is required for RAGAS evaluation.")
    return ChatOpenAI(
        api_key=api_key,
        base_url=os.environ.get("GROQ_BASE_URL", "https://api.groq.com/openai/v1"),
        model=os.environ.get("LLM_MODEL", "llama-3.1-8b-instant"),
        temperature=min(float(os.environ.get("LLM_TEMPERATURE", "0.1")), 0.1),
    )


def build_ragas_embeddings():
    """Create embeddings for RAGAS metrics that need vector similarity."""
    from langchain_community.embeddings import HuggingFaceEmbeddings

    return HuggingFaceEmbeddings(
        model_name=os.environ.get(
            "EMBEDDING_MODEL",
            "sentence-transformers/all-MiniLM-L6-v2",
        )
    )


def summarize_by_category(rows: List[Dict[str, Any]], scores: Dict[str, List[float]]) -> Dict[str, Dict[str, float]]:
    """Aggregate average scores by benchmark category."""
    categories = {}
    for index, row in enumerate(rows):
        category = row["category"]
        categories.setdefault(
            category,
            {
                "count": 0,
                "context_precision": 0.0,
                "context_recall": 0.0,
                "faithfulness": 0.0,
                "answer_relevancy": 0.0,
            },
        )
        categories[category]["count"] += 1
        for metric_name in (
            "context_precision",
            "context_recall",
            "faithfulness",
            "answer_relevancy",
        ):
            categories[category][metric_name] += scores[metric_name][index]

    for category, metrics in categories.items():
        count = metrics["count"] or 1
        for metric_name in (
            "context_precision",
            "context_recall",
            "faithfulness",
            "answer_relevancy",
        ):
            metrics[metric_name] = round(metrics[metric_name] / count, 4)
    return categories


def main() -> None:
    """CLI entrypoint for running RAGAS evaluation."""
    configure_logging()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--benchmark",
        default="validation-dataset/KUBEFLOW_BENCHMARK_FULL_DATASET.md",
        help="Path to the consolidated benchmark markdown file",
    )
    parser.add_argument("--limit", type=int, default=None, help="Optional case limit")
    parser.add_argument(
        "--output",
        default=None,
        help="Optional output path for the RAGAS JSON report",
    )
    args = parser.parse_args()

    try:
        from datasets import Dataset
        from ragas import evaluate
        from ragas.metrics import context_precision, context_recall, faithfulness
        try:
            from ragas.metrics import answer_relevancy
        except ImportError:  # pragma: no cover - version compatibility
            from ragas.metrics import answer_relevance as answer_relevancy  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "RAGAS evaluation dependencies are not installed. "
            "Install agent/requirements.txt in a Python 3.11 environment before running ragas_eval.py."
        ) from exc

    rows = asyncio.run(build_eval_dataset(args.benchmark, limit=args.limit))
    dataset = Dataset.from_list(
        [
            {
                "question": row["question"],
                "ground_truth": row["ground_truth"],
                "answer": row["answer"],
                "contexts": row["contexts"],
            }
            for row in rows
        ]
    )

    llm = build_ragas_llm()
    embeddings = build_ragas_embeddings()
    result = evaluate(
        dataset=dataset,
        metrics=[context_precision, context_recall, faithfulness, answer_relevancy],
        llm=llm,
        embeddings=embeddings,
    )

    score_frame = result.to_pandas()
    scores = {
        "context_precision": score_frame["context_precision"].fillna(0.0).tolist(),
        "context_recall": score_frame["context_recall"].fillna(0.0).tolist(),
        "faithfulness": score_frame["faithfulness"].fillna(0.0).tolist(),
        "answer_relevancy": score_frame["answer_relevancy"].fillna(0.0).tolist(),
    }
    overall = {
        metric_name: round(sum(values) / len(values), 4) if values else 0.0
        for metric_name, values in scores.items()
    }
    overall["overall"] = round(
        sum(overall[name] for name in ("context_precision", "context_recall", "faithfulness", "answer_relevancy")) / 4,
        4,
    )

    payload = {
        "overall": overall,
        "by_category": summarize_by_category(rows, scores),
        "rows": score_frame.to_dict(orient="records"),
    }
    output_path = args.output or (
        f"agent/tests/results/ragas_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"
    )
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    Path(output_path).write_text(json.dumps(payload, indent=2), encoding="utf-8")
    logger.info("Saved RAGAS results to %s", output_path)
    logger.info("Overall scores: %s", json.dumps(overall, indent=2))


if __name__ == "__main__":
    main()
