import os

import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


app = FastAPI(title="router-agent")

WORKER_URL = os.getenv("WORKER_URL", "http://worker-agent:8001/process")


class ChatRequest(BaseModel):
    message: str


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok", "agent": "router-agent"}


@app.post("/chat")
def chat(request: ChatRequest) -> dict:
    try:
        response = requests.post(
            WORKER_URL,
            json={"message": request.message},
            timeout=5,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise HTTPException(status_code=502, detail=f"worker-agent call failed: {exc}") from exc

    return {
        "router_pod": os.getenv("HOSTNAME", "unknown"),
        "worker_url": WORKER_URL,
        "worker_response": response.json(),
    }
