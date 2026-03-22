FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

WORKDIR /app

COPY agent/requirements.txt /tmp/agent-requirements.txt
RUN pip install --no-cache-dir -r /tmp/agent-requirements.txt

# The agent depends on Phase 1 shared retrieval utilities, so we copy both
# the new agent package and the shared pipeline helpers into the image.
COPY agent /app/agent
COPY pipelines/shared /app/pipelines/shared

EXPOSE 8080 8083

CMD ["python", "-m", "agent.core.server"]
