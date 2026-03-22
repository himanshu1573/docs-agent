"""
Golden Dataset Validator

Validates Phase 1 ingestion quality by running similarity searches
against both Milvus collections using a curated set of test questions.

Metrics:
  - Retrieval Precision@3: Is the correct source in the top-3 results?
  - Breakdown by file_type (md, py, go, yaml)

Usage:
  python validation/golden_dataset_validator.py

Requires:
  - Milvus running with both collections populated
  - golden_dataset.csv in the same directory
"""

import csv
import json
import logging
import os
import sys
import argparse
from datetime import datetime, timezone
from typing import Any, Dict, List

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pipelines.shared.embedding_utils import EmbeddingClient
from pipelines.shared.milvus_utils import connect, search
from pipelines.shared.retrieval_strategy import analyze_query, rerank_hits
from pymilvus import Collection

logger = logging.getLogger(__name__)


def load_golden_dataset(csv_path: str) -> List[Dict[str, str]]:
    """Load the golden dataset from CSV.

    Args:
        csv_path: Path to golden_dataset.csv.

    Returns:
        List of dicts with: question, expected_answer, source_file, file_type.
    """
    rows = []
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    logger.info("Loaded %d golden dataset questions.", len(rows))
    return rows


def run_validation(
    golden_dataset_path: str = None,
    top_k: int = 3,
) -> Dict[str, Any]:
    """Run the full validation pipeline.

    Args:
        golden_dataset_path: Path to golden_dataset.csv.
        top_k: Number of results to retrieve per query.

    Returns:
        Validation results dict.
    """
    if golden_dataset_path is None:
        golden_dataset_path = os.path.join(
            os.path.dirname(__file__), "golden_dataset.csv"
        )

    # Load golden dataset
    questions = load_golden_dataset(golden_dataset_path)
    if not questions:
        logger.error("No questions found in golden dataset.")
        return {"error": "Empty golden dataset"}

    # Connect to Milvus
    connect()

    # Initialize embedding client
    embedder = EmbeddingClient()

    # Try to load both collections
    collections = {}
    for name in ["docs_collection", "code_collection"]:
        try:
            col = Collection(name)
            col.load()
            collections[name] = col
            logger.info("Loaded collection: %s (%d entities)", name, col.num_entities)
        except Exception as e:
            logger.warning("Cannot load collection %s: %s", name, e)

    if not collections:
        logger.error("No collections available for search.")
        return {"error": "No collections available"}

    # Run queries
    results = []
    correct_count = 0

    for i, q in enumerate(questions):
        question = q["question"]
        expected_source = q.get("source_file", "")
        file_type = q.get("file_type", "unknown")
        query_analysis = analyze_query(question)

        # Embed an enhanced retrieval query when manifest-heavy hints are available.
        query_vec = embedder.embed_texts([query_analysis["enhanced_query"]])[0]

        # Search ALL collections for every question (cross-collection search)
        # This prevents routing errors where relevant results exist in the
        # "wrong" collection (e.g., a docs question answered by a README in code)
        all_hits = []

        candidate_pool = max(top_k, 8)
        for col_name, col in collections.items():
            # Pick appropriate output fields
            if col_name == "docs_collection":
                out_fields = ["chunk_text", "source_url", "heading"]
            else:
                out_fields = ["chunk_text", "file_path", "symbol_name"]

            hits = search(col, query_vec, top_k=candidate_pool, output_fields=out_fields)
            for h in hits:
                h["collection"] = col_name
            all_hits.extend(hits)

        # Apply a lightweight hybrid rerank so manifest-heavy queries can
        # prefer the most relevant YAML/code hits over broad prose matches.
        top_hits = rerank_hits(all_hits, query_analysis, top_k=top_k)

        # Check if expected source appears in results.
        # Support multi-pattern matching: "pattern_a|pattern_b" means
        # the result is correct if ANY of the patterns appear in the source.
        found = False
        rank = -1
        expected_patterns = [p.strip() for p in expected_source.split("|")] if expected_source else []
        for j, hit in enumerate(top_hits):
            source = hit.get("source_url", "") or hit.get("file_path", "")
            if any(pat in source for pat in expected_patterns):
                found = True
                rank = j + 1
                break

        if found:
            correct_count += 1

        result = {
            "question": question,
            "expected_source": expected_source,
            "file_type": file_type,
            "correct_found": found,
            "rank": rank,
            "retrieved_chunks": [
                {
                    "collection": h.get("collection"),
                    "distance": h.get("distance"),
                    "source": h.get("source_url") or h.get("file_path", ""),
                    "text_preview": str(h.get("chunk_text", ""))[:200],
                }
                for h in top_hits
            ],
        }
        results.append(result)

        logger.info(
            "[%d/%d] Q: '%s...' -> %s (rank=%d)",
            i + 1, len(questions), question[:50],
            "✓" if found else "✗", rank,
        )

    # Compute metrics
    total = len(questions)
    overall_precision = correct_count / total if total > 0 else 0

    # Precision by file type
    type_stats: Dict[str, Dict[str, int]] = {}
    for r in results:
        ft = r["file_type"]
        if ft not in type_stats:
            type_stats[ft] = {"correct": 0, "total": 0}
        type_stats[ft]["total"] += 1
        if r["correct_found"]:
            type_stats[ft]["correct"] += 1

    precision_by_type = {}
    for ft, stats in type_stats.items():
        precision_by_type[ft] = (
            stats["correct"] / stats["total"] if stats["total"] > 0 else 0
        )

    summary = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "total_questions": total,
        "correct_retrievals": correct_count,
        "overall_precision_at_k": round(overall_precision, 4),
        "top_k": top_k,
        "precision_by_file_type": precision_by_type,
        "per_question_results": results,
    }

    logger.info("=" * 60)
    logger.info("VALIDATION RESULTS")
    logger.info("=" * 60)
    logger.info("Total questions: %d", total)
    logger.info("Correct retrievals: %d", correct_count)
    logger.info("Overall Precision@%d: %.2f%%", top_k, overall_precision * 100)
    for ft, prec in precision_by_type.items():
        logger.info("  Precision@%d [%s]: %.2f%%", top_k, ft, prec * 100)

    return summary


def save_results(summary: Dict[str, Any], output_dir: str = None) -> str:
    """Save validation results to a timestamped JSON file.

    Args:
        summary: Validation results dict.
        output_dir: Directory for results. Defaults to validation/results/.

    Returns:
        Path to the saved file.
    """
    if output_dir is None:
        output_dir = os.path.join(os.path.dirname(__file__), "results")

    os.makedirs(output_dir, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    filename = f"run_{timestamp}.json"
    filepath = os.path.join(output_dir, filename)

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    logger.info("Results saved to: %s", filepath)
    return filepath


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    parser = argparse.ArgumentParser(
        description="Validate retrieval quality against the golden dataset."
    )
    parser.add_argument(
        "--golden-dataset",
        default=None,
        help="Optional path to the golden dataset CSV.",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=3,
        help="How many retrieval results to evaluate per question (default: 3).",
    )
    args = parser.parse_args()

    summary = run_validation(
        golden_dataset_path=args.golden_dataset,
        top_k=args.top_k,
    )
    if "error" not in summary:
        save_results(summary)
