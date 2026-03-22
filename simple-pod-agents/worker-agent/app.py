import os

from fastapi import FastAPI
from pydantic import BaseModel


app = FastAPI(title="worker-agent")


class ProcessRequest(BaseModel):
    message: str


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok", "agent": "worker-agent"}


@app.post("/process")
def process(request: ProcessRequest) -> dict[str, str]:
    return {
        "worker_pod": os.getenv("HOSTNAME", "unknown"),
        "received_message": request.message,
        "processed_message": f"Worker processed: {request.message.upper()}",
    }
