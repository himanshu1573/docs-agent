"""Milvus-backed documentation search tool."""

from __future__ import annotations

import asyncio
import logging
import time
from typing import Any, Dict, List

from pymilvus import Collection

from pipelines.shared.embedding_utils import EmbeddingClient
from pipelines.shared.milvus_utils import connect, search
from pipelines.shared.retrieval_strategy import analyze_query, rerank_hits

logger = logging.getLogger(__name__)


class DocsSearchTool:
    """Search the Phase 1 docs collection with the same embedding space."""

    def __init__(self, collection_name: str = "docs_collection") -> None:
        """Initialize the docs search tool."""
        self.collection_name = collection_name
        self.embedder = EmbeddingClient()
        self._collection: Collection | None = None

    def _get_collection(self) -> Collection:
        """Connect to and load the docs collection."""
        if self._collection is None:
            connect()
            self._collection = Collection(self.collection_name)
            self._collection.load()
        return self._collection

    def search(self, query: str, top_k: int = 5) -> Dict[str, Any]:
        """Search the documentation collection and return structured results."""
        started_at = time.perf_counter()
        query_analysis = analyze_query(query)
        vector = self.embedder.embed_texts([str(query_analysis["enhanced_query"])])[0]

        # Phase 1 showed hybrid reranking improves manifest-heavy queries, so we
        # use a slightly larger candidate pool before reranking.
        candidate_pool = max(top_k * 2, 10)
        hits = search(
            self._get_collection(),
            vector,
            top_k=candidate_pool,
            output_fields=[
                "chunk_text",
                "source_url",
                "page_title",
                "heading",
                "section",
                "token_count",
            ],
        )
        for hit in hits:
            hit["collection"] = self.collection_name

        reranked = rerank_hits(hits, query_analysis, top_k=top_k)
        duration_ms = int((time.perf_counter() - started_at) * 1000)
        results = [
            {
                "chunk_text": hit.get("chunk_text", ""),
                "source_url": hit.get("source_url", ""),
                "page_title": hit.get("page_title", ""),
                "heading": hit.get("heading", ""),
                "section": hit.get("section", ""),
                "score": float(hit.get("rerank_score", hit.get("distance", 0.0))),
            }
            for hit in reranked
        ]
        logger.info(
            "Docs search complete for query=%r results=%d duration_ms=%d",
            query,
            len(results),
            duration_ms,
        )
        return {
            "results": results,
            "metadata": {
                "collection": self.collection_name,
                "retrieval_time_ms": duration_ms,
                "total_results": len(results),
            },
        }

    async def asearch(self, query: str, top_k: int = 5) -> Dict[str, Any]:
        """Async wrapper for docs search."""
        return await asyncio.to_thread(self.search, query, top_k)


def search_kubeflow_docs(query: str, top_k: int = 5) -> Dict[str, Any]:
    """Module-level entrypoint for docs search."""
    return DocsSearchTool().search(query=query, top_k=top_k)
