"""Shared state and response models for the Phase 2 agent."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    """Incoming query payload for the HTTP API."""

    question: str = Field(..., min_length=1, description="User question")
    session_id: Optional[str] = Field(
        default=None,
        description="Optional session identifier for future conversational state",
    )


class SourceCitation(BaseModel):
    """Serializable source citation returned to clients."""

    title: str
    url_or_path: str
    score: float
    collection: str


class RetrievalMetadata(BaseModel):
    """Structured retrieval telemetry."""

    collections_queried: List[str]
    total_chunks_retrieved: int
    retrieval_time_ms: int


class GenerationMetadata(BaseModel):
    """Structured generation telemetry."""

    model: str
    tokens_used: int = 0
    latency_ms: int = 0
    degraded: bool = False
    streamed: bool = False


class QueryResponse(BaseModel):
    """Structured response emitted by the Phase 2 API."""

    answer: str
    intent: str
    sources: List[SourceCitation]
    retrieval_metadata: RetrievalMetadata
    generation_metadata: GenerationMetadata
    confidence: float


@dataclass
class AgentState:
    """Internal execution state for a single question."""

    question: str
    session_id: Optional[str] = None
    intent: str = "hybrid"
    docs_results: List[Dict[str, Any]] = field(default_factory=list)
    code_results: List[Dict[str, Any]] = field(default_factory=list)
    combined_results: List[Dict[str, Any]] = field(default_factory=list)
    context_blocks: List[str] = field(default_factory=list)
    answer: str = ""
    retrieval_time_ms: int = 0
    generation_time_ms: int = 0
    tokens_used: int = 0
    degraded: bool = False
