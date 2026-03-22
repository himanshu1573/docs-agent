"""
Docs Ingestion — Loader Component

Loads embedded documentation chunks into the Milvus docs_collection.
Implements upsert pattern using chunk_id as primary key to handle re-runs.

Environment variables:
  MILVUS_HOST: Milvus server host (default: localhost)
  MILVUS_PORT: Milvus server port (default: 19530)
  MILVUS_TOKEN: Authentication token (default: empty)
"""

import json
import logging
import os
import sys
from typing import Any, Dict, List

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

from pymilvus import (Collection, CollectionSchema, DataType, FieldSchema,
                      connections, utility)

from pipelines.shared.milvus_utils import connect, create_collection_if_not_exists, upsert_batch
from backend.schemas.docs_collection_schema import (
    COLLECTION_NAME,
    get_docs_fields,
    get_docs_index_params,
)

logger = logging.getLogger(__name__)


def should_recreate_collection() -> bool:
    """Return whether the loader should drop and recreate the collection.

    This is disabled by default so local re-runs behave idempotently.
    Set `MILVUS_DROP_EXISTING=true` only when an explicit schema refresh is
    required during development.
    """
    return os.environ.get("MILVUS_DROP_EXISTING", "false").lower() == "true"


def load_to_milvus(
    chunks: List[Dict[str, Any]],
    collection_name: str = None,
) -> Dict[str, int]:
    """Load embedded chunks into the Milvus docs_collection.

    Args:
        chunks: List of chunk dicts with embeddings.
        collection_name: Override collection name.

    Returns:
        Ingestion summary with inserted, failed, total counts.
    """
    col_name = collection_name or COLLECTION_NAME

    # Connect to Milvus
    connect()

    # Recreate only when explicitly requested.
    if should_recreate_collection() and utility.has_collection(col_name):
        utility.drop_collection(col_name)
        logger.info("Dropped existing collection %s for schema refresh", col_name)

    # Ensure collection exists
    fields = get_docs_fields()
    index_params = get_docs_index_params()
    collection = create_collection_if_not_exists(
        collection_name=col_name,
        fields=fields,
        description="Kubeflow documentation chunks for RAG retrieval",
        index_field="embedding",
        index_params=index_params,
    )

    # Prepare rows — only include fields that match the schema
    rows = []
    for chunk in chunks:
        if "embedding" not in chunk:
            logger.warning("Skipping chunk without embedding: %s", chunk.get("chunk_id"))
            continue

        row = {
            "chunk_id": str(chunk["chunk_id"])[:128],
            "source_url": str(chunk.get("source_url", ""))[:512],
            "page_title": str(chunk.get("page_title", ""))[:256],
            "heading": str(chunk.get("heading", ""))[:256],
            "section": str(chunk.get("section", ""))[:128],
            "chunk_text": str(chunk.get("chunk_text", ""))[:8192],
            "token_count": int(chunk.get("token_count", 0)),
            "chunk_index": int(chunk.get("chunk_index", 0)),
            "crawled_at": str(chunk.get("crawled_at", ""))[:64],
            "embedding": chunk["embedding"],
        }
        rows.append(row)

    if not rows:
        logger.warning("No valid rows to insert.")
        return {"inserted": 0, "failed": 0, "total": 0, "skipped": len(chunks)}

    # Upsert in batches
    summary = upsert_batch(collection, rows, batch_size=100)
    summary["skipped"] = len(chunks) - len(rows)

    logger.info(
        "Docs ingestion complete: %d inserted, %d failed, %d skipped",
        summary["inserted"], summary["failed"], summary["skipped"],
    )
    return summary


def load_from_file(input_path: str) -> List[Dict[str, Any]]:
    """Load embedded chunks from a JSONL file.

    Args:
        input_path: Path to JSONL file with embedded chunks.

    Returns:
        List of chunk dicts.
    """
    chunks = []
    with open(input_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                chunks.append(json.loads(line))
    logger.info("Loaded %d chunks from %s", len(chunks), input_path)
    return chunks


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    logger.info("=== Docs Loader Smoke Test ===")
    logger.info("This test requires Milvus running at localhost:19530")
    logger.info("Start Milvus: cd backend && docker-compose up -d")
    # If a test file exists, load it
    test_file = "/tmp/docs_embedded_test.jsonl"
    if os.path.exists(test_file):
        chunks = load_from_file(test_file)
        summary = load_to_milvus(chunks)
        logger.info("Summary: %s", summary)
    else:
        logger.info("No test file found at %s. Skipping.", test_file)
