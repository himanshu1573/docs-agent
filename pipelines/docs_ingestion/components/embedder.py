"""
Docs Ingestion — Embedder Component

Embeds chunked documentation using configurable embedding model.
Default: sentence-transformers/all-MiniLM-L6-v2 (384 dimensions).

Delegates to shared embedding_utils for model loading, batching,
and retry logic.

Environment variables:
  EMBEDDING_MODEL: Model name/path (default: sentence-transformers/all-MiniLM-L6-v2)
  OPENAI_API_KEY: Required only when EMBEDDING_MODEL=openai
"""

import json
import logging
import os
import sys
from typing import Any, Dict, List

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

from pipelines.shared.embedding_utils import EmbeddingClient

logger = logging.getLogger(__name__)


def embed_chunks(
    chunks: List[Dict[str, Any]],
    batch_size: int = 32,
) -> List[Dict[str, Any]]:
    """Embed all chunks and add the embedding vector to each chunk dict.

    Args:
        chunks: List of chunk dicts (must have 'chunk_text' key).
        batch_size: Batch size for embedding.

    Returns:
        Same chunk dicts with added 'embedding' key (list[float]).
    """
    if not chunks:
        logger.warning("No chunks to embed.")
        return []

    client = EmbeddingClient(batch_size=batch_size)
    texts = [chunk["chunk_text"] for chunk in chunks]

    logger.info("Embedding %d chunks with model: %s", len(texts), client.model_name)
    embeddings = client.embed_texts(texts)

    for chunk, embedding in zip(chunks, embeddings):
        chunk["embedding"] = embedding

    logger.info("Embedding complete. %d chunks embedded.", len(chunks))
    return chunks


def load_chunks(input_path: str) -> List[Dict[str, Any]]:
    """Load chunks from a JSONL file.

    Args:
        input_path: Path to JSONL file.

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


def save_embedded_chunks(chunks: List[Dict[str, Any]], output_path: str) -> None:
    """Save embedded chunks to a JSONL file.

    Args:
        chunks: List of chunk dicts with embeddings.
        output_path: Path to write the file.
    """
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        for chunk in chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + "\n")
    logger.info("Saved %d embedded chunks to %s", len(chunks), output_path)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    # Smoke test
    test_chunks = [
        {
            "chunk_id": "test001",
            "chunk_text": "Kubeflow Pipelines is an ML workflow platform built on Kubernetes.",
            "source_url": "https://www.kubeflow.org/docs/components/pipelines/",
            "page_title": "Kubeflow Pipelines",
            "heading": "Overview",
            "section": "components",
            "token_count": 12,
            "chunk_index": 0,
            "crawled_at": "2026-03-20T12:00:00Z",
        },
        {
            "chunk_id": "test002",
            "chunk_text": "KServe provides serverless inference on Kubernetes with autoscaling.",
            "source_url": "https://www.kubeflow.org/docs/components/kserve/",
            "page_title": "KServe",
            "heading": "Introduction",
            "section": "components",
            "token_count": 10,
            "chunk_index": 0,
            "crawled_at": "2026-03-20T12:00:00Z",
        },
    ]

    result = embed_chunks(test_chunks)
    for chunk in result:
        logger.info(
            "  chunk_id=%s, embedding_dim=%d",
            chunk["chunk_id"], len(chunk["embedding"]),
        )
