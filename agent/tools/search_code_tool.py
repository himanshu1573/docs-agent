"""Milvus-backed code and manifest search tool."""

from __future__ import annotations

import asyncio
import logging
import os
import time
from typing import Any, Dict, List

from pymilvus import Collection

from pipelines.shared.embedding_utils import EmbeddingClient
from pipelines.shared.milvus_utils import connect, search
from pipelines.shared.retrieval_strategy import analyze_query, rerank_hits

logger = logging.getLogger(__name__)

FILE_TYPE_MAP = {
    "yaml": {".yaml", ".yml", "yaml", "yml"},
    "md": {".md", "md", "markdown"},
    "py": {".py", "py", "python"},
    "go": {".go", "go", "golang"},
}


def build_github_link(file_path: str, commit_sha: str = "") -> str:
    """Build a stable GitHub citation URL from repo path and commit SHA."""
    repo_url = os.environ.get(
        "KUBEFLOW_MANIFESTS_REPO",
        "https://github.com/kubeflow/manifests",
    ).removesuffix(".git")
    ref = commit_sha or "master"
    return f"{repo_url}/blob/{ref}/{file_path.lstrip('/')}"


class CodeSearchTool:
    """Search the Phase 1 code collection with manifest-aware reranking."""

    def __init__(self, collection_name: str = "code_collection") -> None:
        """Initialize the code search tool."""
        self.collection_name = collection_name
        self.embedder = EmbeddingClient()
        self._collection: Collection | None = None

    def _get_collection(self) -> Collection:
        """Connect to and load the code collection."""
        if self._collection is None:
            connect()
            self._collection = Collection(self.collection_name)
            self._collection.load()
        return self._collection

    def _matches_file_type(self, hit: Dict[str, Any], file_type: str) -> bool:
        """Check if a hit matches the optional file type filter."""
        allowed = FILE_TYPE_MAP.get(file_type.lower())
        if not allowed:
            return True
        extension = str(hit.get("extension", "")).lower()
        language = str(hit.get("language", "")).lower()
        return extension in allowed or language in allowed

    def search(
        self,
        query: str,
        top_k: int = 5,
        file_type: str | None = None,
    ) -> Dict[str, Any]:
        """Search the code collection and return structured results."""
        started_at = time.perf_counter()
        query_analysis = analyze_query(query)
        vector = self.embedder.embed_texts([str(query_analysis["enhanced_query"])])[0]

        candidate_pool = max(top_k * 3, 12)
        hits = search(
            self._get_collection(),
            vector,
            top_k=candidate_pool,
            output_fields=[
                "chunk_text",
                "file_path",
                "extension",
                "language",
                "symbol_name",
                "folder_context",
                "start_line",
                "end_line",
                "commit_sha",
                "chunk_index",
            ],
        )
        filtered_hits: List[Dict[str, Any]] = []
        for hit in hits:
            hit["collection"] = self.collection_name
            if file_type and not self._matches_file_type(hit, file_type):
                continue
            filtered_hits.append(hit)

        reranked = rerank_hits(
            filtered_hits or hits,
            query_analysis,
            top_k=top_k,
        )
        duration_ms = int((time.perf_counter() - started_at) * 1000)
        results = [
            {
                "chunk_text": hit.get("chunk_text", ""),
                "file_path": hit.get("file_path", ""),
                "language": hit.get("language", ""),
                "extension": hit.get("extension", ""),
                "symbol_name": hit.get("symbol_name", ""),
                "folder_context": hit.get("folder_context", ""),
                "start_line": int(hit.get("start_line", 0) or 0),
                "end_line": int(hit.get("end_line", 0) or 0),
                "commit_sha": hit.get("commit_sha", ""),
                "source_url": build_github_link(
                    str(hit.get("file_path", "")),
                    str(hit.get("commit_sha", "")),
                ),
                "score": float(hit.get("rerank_score", hit.get("distance", 0.0))),
            }
            for hit in reranked
        ]
        logger.info(
            "Code search complete for query=%r file_type=%s results=%d duration_ms=%d",
            query,
            file_type,
            len(results),
            duration_ms,
        )
        return {
            "results": results,
            "metadata": {
                "collection": self.collection_name,
                "retrieval_time_ms": duration_ms,
                "file_type": file_type,
                "total_results": len(results),
            },
        }

    async def asearch(
        self,
        query: str,
        top_k: int = 5,
        file_type: str | None = None,
    ) -> Dict[str, Any]:
        """Async wrapper for code search."""
        return await asyncio.to_thread(self.search, query, top_k, file_type)


def search_kubeflow_code(
    query: str,
    top_k: int = 5,
    file_type: str | None = None,
) -> Dict[str, Any]:
    """Module-level entrypoint for code search."""
    return CodeSearchTool().search(query=query, top_k=top_k, file_type=file_type)
