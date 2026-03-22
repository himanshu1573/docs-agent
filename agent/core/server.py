"""FastAPI server for the Phase 2 Kubeflow RAG agent."""

from __future__ import annotations

import json
import logging
import os
from typing import Any, Dict

import httpx
import uvicorn
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
from pymilvus import Collection
from dotenv import load_dotenv

from agent.core.rag_agent import RAGAgent
from agent.core.state import QueryRequest, QueryResponse
from pipelines.shared.milvus_utils import connect

logging.basicConfig(
    level=os.environ.get("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(title="kubeflow-rag-agent", version="0.2.0")
agent = RAGAgent()


@app.post("/query", response_model=QueryResponse)
async def query(request: QueryRequest) -> QueryResponse:
    """Run a synchronous grounded query against the agent."""
    try:
        return await agent.answer_question(
            question=request.question,
            session_id=request.session_id,
        )
    except Exception as exc:
        logger.exception("Query handling failed: %s", exc)
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.websocket("/ws/query")
async def ws_query(websocket: WebSocket) -> None:
    """Stream query execution events and answer tokens over WebSocket."""
    await websocket.accept()
    try:
        while True:
            payload = await websocket.receive_json()
            question = str(payload.get("question", "")).strip()
            session_id = payload.get("session_id")
            if not question:
                await websocket.send_json(
                    {"event": "error", "message": "question is required"}
                )
                continue

            async def emit(event: Dict[str, Any]) -> None:
                await websocket.send_json(event)

            response, _ = await agent.run_with_state(
                question=question,
                session_id=session_id,
                event_callback=emit,
            )
            await websocket.send_json(
                {"event": "done", "response": response.model_dump()}
            )
    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected")
    except Exception as exc:
        logger.exception("WebSocket query failed: %s", exc)
        await websocket.send_json({"event": "error", "message": str(exc)})


@app.get("/health")
async def health() -> JSONResponse:
    """Verify Milvus collections are reachable and the Groq endpoint responds."""
    status = {"milvus": False, "groq": False}
    details: Dict[str, Any] = {}

    try:
        connect()
        docs_collection = Collection("docs_collection")
        code_collection = Collection("code_collection")
        docs_collection.load()
        code_collection.load()
        status["milvus"] = True
        details["docs_entities"] = docs_collection.num_entities
        details["code_entities"] = code_collection.num_entities
    except Exception as exc:
        details["milvus_error"] = str(exc)

    api_key = os.environ.get("GROQ_API_KEY", "")
    if api_key:
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                response = await client.get(
                    f"{agent.base_url}/models",
                    headers={"Authorization": f"Bearer {api_key}"},
                )
                response.raise_for_status()
            status["groq"] = True
        except Exception as exc:
            details["groq_error"] = str(exc)
    else:
        details["groq_error"] = "GROQ_API_KEY is not configured"

    healthy = all(status.values())
    payload = {
        "status": "ok" if healthy else "degraded",
        "checks": status,
        "details": details,
    }
    return JSONResponse(status_code=200 if healthy else 503, content=payload)


def main() -> None:
    """Run the FastAPI app with uvicorn."""
    uvicorn.run(
        "agent.core.server:app",
        host="0.0.0.0",
        port=int(os.environ.get("API_SERVER_PORT", "8080")),
        reload=False,
    )


if __name__ == "__main__":
    load_dotenv()
    main()
