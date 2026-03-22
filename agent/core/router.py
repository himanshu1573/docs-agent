"""Intent router for Phase 2 docs-agent queries."""

from __future__ import annotations

import logging
import os
from typing import Literal

import httpx

from pipelines.shared.retrieval_strategy import analyze_query

logger = logging.getLogger(__name__)

RouterIntent = Literal["docs", "code", "hybrid"]

CLASSIFICATION_PROMPT = """You are a query router for Kubeflow documentation.
Classify the following query into exactly one category: DOCS (conceptual questions about Kubeflow features, tutorials, getting started, architecture), CODE (questions about specific YAML manifests, Python functions, Go code, deployment configs, debugging), or HYBRID (needs both conceptual explanation and code examples).
Respond with only one word: DOCS, CODE, or HYBRID.
Query: {query}"""


class RouterAgent:
    """LLM-backed intent router with safe hybrid fallback behavior."""

    def __init__(self) -> None:
        """Initialize router configuration from environment variables."""
        self.api_key = os.environ.get("GROQ_API_KEY", "")
        self.model = os.environ.get("LLM_MODEL", "llama-3.1-8b-instant")
        self.temperature = float(os.environ.get("LLM_TEMPERATURE", "0.1"))
        self.base_url = os.environ.get(
            "GROQ_BASE_URL",
            "https://api.groq.com/openai/v1",
        )
        self.timeout = float(os.environ.get("GROQ_TIMEOUT_SECONDS", "20"))

    def _heuristic_fallback(self, query: str) -> RouterIntent:
        """Fallback to retrieval hints when the LLM router is unavailable."""
        analysis = analyze_query(query)
        if analysis.get("prefer_code"):
            return "code"
        if analysis.get("prefer_docs"):
            return "docs"
        return "hybrid"

    async def classify(self, query: str) -> RouterIntent:
        """Classify a query as docs, code, or hybrid."""
        if not self.api_key:
            fallback = self._heuristic_fallback(query)
            logger.warning(
                "GROQ_API_KEY is not configured; using heuristic router fallback for query=%r result=%s",
                query,
                fallback,
            )
            return fallback

        payload = {
            "model": self.model,
            "temperature": min(self.temperature, 0.1),
            "max_tokens": 4,
            "messages": [
                {
                    "role": "user",
                    "content": CLASSIFICATION_PROMPT.format(query=query),
                }
            ],
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload,
                )
                response.raise_for_status()
                data = response.json()
            content = (
                data.get("choices", [{}])[0]
                .get("message", {})
                .get("content", "")
                .strip()
                .lower()
            )
            if content.startswith("docs"):
                result: RouterIntent = "docs"
            elif content.startswith("code"):
                result = "code"
            elif content.startswith("hybrid"):
                result = "hybrid"
            else:
                result = "hybrid"
            logger.info("Classified query=%r as intent=%s", query, result)
            return result
        except Exception as exc:
            fallback = self._heuristic_fallback(query)
            logger.warning(
                "Intent classification failed for query=%r: %s. Falling back to %s.",
                query,
                exc,
                fallback,
            )
            return fallback
