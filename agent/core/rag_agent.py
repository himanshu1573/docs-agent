"""Main Phase 2 RAG orchestration layer."""

from __future__ import annotations

import asyncio
import json
import logging
import os
import time
from typing import Any, Awaitable, Callable, Dict, List, Optional, Tuple

import httpx
try:
    import tiktoken
except ImportError:  # pragma: no cover - local fallback for lean environments
    tiktoken = None

from agent.core.router import RouterAgent
from agent.core.state import AgentState, GenerationMetadata, QueryResponse, RetrievalMetadata, SourceCitation
from agent.tools.search_code_tool import CodeSearchTool
from agent.tools.search_docs_tool import DocsSearchTool

logger = logging.getLogger(__name__)

EventCallback = Callable[[Dict[str, Any]], Awaitable[None]]

SYSTEM_PROMPT = """You are the Kubeflow Documentation Assistant — an expert on Kubeflow architecture, components, and deployment.
You answer questions STRICTLY based on the provided context.
Rules:
1. If the context contains the answer, provide it clearly with citations.
2. If the context does NOT contain the answer, say exactly: "I could not find information about this in the Kubeflow documentation. Please check https://kubeflow.org directly."
3. NEVER fabricate information, version numbers, config values, or code that is not in the context.
4. Always end your response with the source citation in format: Source: [page_title] — [url_or_file_path]."""

NO_CONTEXT_MESSAGE = (
    "I could not find information about this in the Kubeflow documentation. "
    "Please check https://kubeflow.org directly."
)
MILVUS_UNAVAILABLE_MESSAGE = (
    "Live documentation context is currently unreachable. Please try again shortly."
)


class RAGAgent:
    """Coordinates routing, retrieval, answer generation, and response shaping."""

    def __init__(self) -> None:
        """Initialize shared clients and runtime configuration."""
        self.router = RouterAgent()
        self.docs_tool = DocsSearchTool()
        self.code_tool = CodeSearchTool()
        self.api_key = os.environ.get("GROQ_API_KEY", "")
        self.base_url = os.environ.get(
            "GROQ_BASE_URL",
            "https://api.groq.com/openai/v1",
        )
        self.model = os.environ.get("LLM_MODEL", "llama-3.1-8b-instant")
        self.temperature = float(os.environ.get("LLM_TEMPERATURE", "0.1"))
        self.timeout = float(os.environ.get("GROQ_TIMEOUT_SECONDS", "60"))
        self.max_context_tokens = int(os.environ.get("MAX_CONTEXT_TOKENS", "3000"))
        self.tokenizer = (
            tiktoken.get_encoding("cl100k_base") if tiktoken is not None else None
        )

    def _count_tokens(self, text: str) -> int:
        """Count tokens using a general-purpose tokenizer for context trimming."""
        if self.tokenizer is None:
            # Rough fallback: around 0.75 words per token for English technical text.
            return max(1, int(len(text.split()) / 0.75))
        return len(self.tokenizer.encode(text))

    def _truncate_to_tokens(self, text: str, max_tokens: int) -> str:
        """Truncate a string to a token budget."""
        if self.tokenizer is None:
            words = text.split()
            approximate_word_budget = max(1, int(max_tokens * 0.75))
            return " ".join(words[:approximate_word_budget])
        encoded = self.tokenizer.encode(text)
        if len(encoded) <= max_tokens:
            return text
        return self.tokenizer.decode(encoded[:max_tokens])

    def _infer_file_type(self, question: str) -> Optional[str]:
        """Infer an optional file type filter from the user question."""
        lowered = question.lower()
        if any(term in lowered for term in ("yaml", "manifest", "kustomization")):
            return "yaml"
        if any(term in lowered for term in ("python", ".py", "function")):
            return "py"
        if any(term in lowered for term in ("golang", " go ", ".go")):
            return "go"
        if any(term in lowered for term in ("readme", "markdown", ".md")):
            return "md"
        return None

    async def _emit(
        self,
        callback: Optional[EventCallback],
        payload: Dict[str, Any],
    ) -> None:
        """Emit a streaming event if a callback is configured."""
        if callback is not None:
            await callback(payload)

    def _format_source_title(self, hit: Dict[str, Any]) -> str:
        """Generate a human-readable source title from a retrieval hit."""
        return (
            str(hit.get("page_title"))
            or str(hit.get("heading"))
            or str(hit.get("symbol_name"))
            or str(hit.get("file_path"))
            or "Unknown source"
        )

    def _format_source_location(self, hit: Dict[str, Any]) -> str:
        """Generate a citation URL or file path for a retrieval hit."""
        return (
            str(hit.get("source_url"))
            or str(hit.get("file_path"))
            or ""
        )

    def _build_context(self, hits: List[Dict[str, Any]]) -> List[str]:
        """Convert retrieved hits into context blocks and trim to the budget."""
        blocks: List[str] = []
        used_tokens = 0
        for index, hit in enumerate(hits, start=1):
            collection = "CODE" if hit.get("file_path") else "DOCS"
            heading = hit.get("heading") or hit.get("symbol_name") or "N/A"
            location = self._format_source_location(hit)
            title = self._format_source_title(hit)
            block = (
                f"[{index}] {collection}\n"
                f"Title: {title}\n"
                f"HeadingOrSymbol: {heading}\n"
                f"Source: {location}\n"
                f"Score: {float(hit.get('score', 0.0)):.4f}\n"
                f"Content:\n{hit.get('chunk_text', '')}"
            )
            block_tokens = self._count_tokens(block)
            if used_tokens + block_tokens <= self.max_context_tokens:
                blocks.append(block)
                used_tokens += block_tokens
                continue

            remaining = self.max_context_tokens - used_tokens
            if remaining <= 0:
                break

            truncated = self._truncate_to_tokens(block, remaining)
            if truncated.strip():
                blocks.append(truncated)
            break
        return blocks

    def _build_sources(self, hits: List[Dict[str, Any]]) -> List[SourceCitation]:
        """Convert hits to unique serialized citations."""
        seen = set()
        sources: List[SourceCitation] = []
        for hit in hits:
            location = self._format_source_location(hit)
            if not location or location in seen:
                continue
            seen.add(location)
            collection = "code" if hit.get("file_path") else "docs"
            sources.append(
                SourceCitation(
                    title=self._format_source_title(hit),
                    url_or_path=location,
                    score=round(float(hit.get("score", 0.0)), 4),
                    collection=collection,
                )
            )
        return sources

    def _build_confidence(self, hits: List[Dict[str, Any]]) -> float:
        """Compute a coarse confidence score from the top retrieved hits."""
        if not hits:
            return 0.0
        top_scores = [float(hit.get("score", 0.0)) for hit in hits[:3]]
        average = sum(top_scores) / len(top_scores)
        return max(0.0, min(1.0, average))

    async def _generate_non_streaming(
        self,
        question: str,
        context_blocks: List[str],
    ) -> Tuple[str, int]:
        """Generate an answer using a normal chat completion request."""
        context = "\n\n".join(context_blocks)
        payload = {
            "model": self.model,
            "temperature": min(self.temperature, 0.1),
            "max_tokens": 800,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": (
                        f"Context:\n{context}\n\n"
                        f"Question: {question}\n\n"
                        "Answer using only the context above. Use citations."
                    ),
                },
            ],
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
        answer = (
            data.get("choices", [{}])[0]
            .get("message", {})
            .get("content", "")
            .strip()
        )
        usage = data.get("usage", {})
        total_tokens = int(usage.get("total_tokens", 0) or 0)
        return answer, total_tokens

    async def _generate_streaming(
        self,
        question: str,
        context_blocks: List[str],
        callback: EventCallback,
    ) -> Tuple[str, int]:
        """Generate an answer with SSE token streaming."""
        context = "\n\n".join(context_blocks)
        payload = {
            "model": self.model,
            "temperature": min(self.temperature, 0.1),
            "max_tokens": 800,
            "stream": True,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": (
                        f"Context:\n{context}\n\n"
                        f"Question: {question}\n\n"
                        "Answer using only the context above. Use citations."
                    ),
                },
            ],
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        parts: List[str] = []
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            async with client.stream(
                "POST",
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line.startswith("data: "):
                        continue
                    data = line[6:]
                    if data == "[DONE]":
                        break
                    chunk = json.loads(data)
                    delta = chunk.get("choices", [{}])[0].get("delta", {})
                    content = delta.get("content")
                    if content:
                        parts.append(content)
                        await callback({"event": "chunk", "content": content})
        answer = "".join(parts).strip()
        token_count = self._count_tokens(answer)
        return answer, token_count

    async def _generate_answer(
        self,
        state: AgentState,
        callback: Optional[EventCallback] = None,
    ) -> Tuple[str, GenerationMetadata]:
        """Generate a grounded answer with retry and graceful fallback."""
        if not self.api_key:
            answer = self._fallback_answer_from_context(state)
            return answer, GenerationMetadata(
                model=self.model,
                tokens_used=self._count_tokens(answer),
                latency_ms=0,
                degraded=True,
                streamed=bool(callback),
            )

        for attempt, delay in enumerate((0, 2, 4, 8), start=1):
            if delay:
                await asyncio.sleep(delay)
            started_at = time.perf_counter()
            try:
                if callback is None:
                    answer, tokens_used = await self._generate_non_streaming(
                        state.question,
                        state.context_blocks,
                    )
                else:
                    answer, tokens_used = await self._generate_streaming(
                        state.question,
                        state.context_blocks,
                        callback,
                    )
                latency_ms = int((time.perf_counter() - started_at) * 1000)
                return answer, GenerationMetadata(
                    model=self.model,
                    tokens_used=tokens_used,
                    latency_ms=latency_ms,
                    degraded=False,
                    streamed=bool(callback),
                )
            except Exception as exc:
                logger.warning(
                    "Groq generation attempt %d failed for question=%r: %s",
                    attempt,
                    state.question,
                    exc,
                )

        answer = self._fallback_answer_from_context(state)
        return answer, GenerationMetadata(
            model=self.model,
            tokens_used=self._count_tokens(answer),
            latency_ms=0,
            degraded=True,
            streamed=bool(callback),
        )

    def _fallback_answer_from_context(self, state: AgentState) -> str:
        """Return grounded snippets directly if LLM generation is unavailable."""
        snippets = []
        for index, hit in enumerate(state.combined_results[:3], start=1):
            title = self._format_source_title(hit)
            location = self._format_source_location(hit)
            snippet = self._truncate_to_tokens(str(hit.get("chunk_text", "")), 180)
            snippets.append(
                f"[{index}] {title}\n{snippet}\nSource: {title} — {location}"
            )
        if not snippets:
            return NO_CONTEXT_MESSAGE
        return (
            "LLM generation is temporarily unavailable, so I am returning the top grounded context snippets instead.\n\n"
            + "\n\n".join(snippets)
        )

    async def run_with_state(
        self,
        question: str,
        session_id: Optional[str] = None,
        event_callback: Optional[EventCallback] = None,
    ) -> Tuple[QueryResponse, AgentState]:
        """Execute the full RAG flow and return both response and internal state."""
        state = AgentState(question=question, session_id=session_id)

        retrieval_started = time.perf_counter()
        intent = await self.router.classify(question)
        state.intent = intent
        await self._emit(
            event_callback,
            {"event": "thinking", "intent": intent, "question": question},
        )

        file_type = self._infer_file_type(question)
        try:
            if intent == "docs":
                await self._emit(
                    event_callback,
                    {"event": "searching", "collection": "docs", "query": question},
                )
                docs_payload = await self.docs_tool.asearch(question, top_k=5)
                state.docs_results = docs_payload["results"]
            elif intent == "code":
                await self._emit(
                    event_callback,
                    {
                        "event": "searching",
                        "collection": "code",
                        "query": question,
                        "file_type": file_type,
                    },
                )
                code_payload = await self.code_tool.asearch(
                    question,
                    top_k=5,
                    file_type=file_type,
                )
                state.code_results = code_payload["results"]
            else:
                await self._emit(
                    event_callback,
                    {"event": "searching", "collection": "docs", "query": question},
                )
                await self._emit(
                    event_callback,
                    {
                        "event": "searching",
                        "collection": "code",
                        "query": question,
                        "file_type": file_type,
                    },
                )
                docs_payload, code_payload = await asyncio.gather(
                    self.docs_tool.asearch(question, top_k=5),
                    self.code_tool.asearch(question, top_k=5, file_type=file_type),
                )
                state.docs_results = docs_payload["results"]
                state.code_results = code_payload["results"]
        except Exception as exc:
            logger.error("Retrieval failed for question=%r: %s", question, exc)
            response = QueryResponse(
                answer=MILVUS_UNAVAILABLE_MESSAGE,
                intent=intent,
                sources=[],
                retrieval_metadata=RetrievalMetadata(
                    collections_queried=["docs_collection", "code_collection"]
                    if intent == "hybrid"
                    else [f"{intent}_collection"],
                    total_chunks_retrieved=0,
                    retrieval_time_ms=int((time.perf_counter() - retrieval_started) * 1000),
                ),
                generation_metadata=GenerationMetadata(
                    model=self.model,
                    degraded=True,
                    streamed=bool(event_callback),
                ),
                confidence=0.0,
            )
            return response, state

        combined = sorted(
            state.docs_results + state.code_results,
            key=lambda item: float(item.get("score", 0.0)),
            reverse=True,
        )[:8]
        state.combined_results = combined
        state.context_blocks = self._build_context(combined)
        state.retrieval_time_ms = int((time.perf_counter() - retrieval_started) * 1000)

        if not state.context_blocks:
            response = QueryResponse(
                answer=NO_CONTEXT_MESSAGE,
                intent=intent,
                sources=[],
                retrieval_metadata=RetrievalMetadata(
                    collections_queried=[
                        name
                        for name, results in (
                            ("docs_collection", state.docs_results),
                            ("code_collection", state.code_results),
                        )
                        if results
                    ],
                    total_chunks_retrieved=len(combined),
                    retrieval_time_ms=state.retrieval_time_ms,
                ),
                generation_metadata=GenerationMetadata(
                    model=self.model,
                    degraded=False,
                    streamed=bool(event_callback),
                ),
                confidence=0.0,
            )
            return response, state

        answer, generation_metadata = await self._generate_answer(state, event_callback)
        sources = self._build_sources(combined)
        if sources and "Source:" not in answer:
            source_lines = "\n".join(
                f"Source: {source.title} — {source.url_or_path}"
                for source in sources[:3]
            )
            answer = f"{answer.rstrip()}\n\n{source_lines}"

        state.answer = answer
        state.generation_time_ms = generation_metadata.latency_ms
        state.tokens_used = generation_metadata.tokens_used
        state.degraded = generation_metadata.degraded

        response = QueryResponse(
            answer=answer,
            intent=intent,
            sources=sources,
            retrieval_metadata=RetrievalMetadata(
                collections_queried=[
                    collection
                    for collection, results in (
                        ("docs_collection", state.docs_results),
                        ("code_collection", state.code_results),
                    )
                    if results
                ],
                total_chunks_retrieved=len(combined),
                retrieval_time_ms=state.retrieval_time_ms,
            ),
            generation_metadata=generation_metadata,
            confidence=self._build_confidence(combined),
        )
        return response, state

    async def answer_question(
        self,
        question: str,
        session_id: Optional[str] = None,
    ) -> QueryResponse:
        """Convenience method for non-streaming query execution."""
        response, _ = await self.run_with_state(question, session_id=session_id)
        return response
