# Simple Pod-to-Pod Agents Demo

This example shows a minimal pod-to-pod agent communication flow on Kubernetes.

There are two agents:

- `router-agent`: receives the user request and forwards it to the worker
- `worker-agent`: processes the request and returns a simple response

The communication happens over Kubernetes Services using in-cluster DNS.

## Flow

1. Send a request to `router-agent`
2. `router-agent` calls `worker-agent` at `http://worker-agent:8001/process`
3. `worker-agent` returns a processed response
4. `router-agent` returns the combined result

## Files

- `router-agent/app.py`: HTTP API for the router agent
- `router-agent/Dockerfile`: container image for the router agent
- `worker-agent/app.py`: HTTP API for the worker agent
- `worker-agent/Dockerfile`: container image for the worker agent
- `requirements.txt`: shared Python dependencies
- `k8s/agents.yaml`: Deployments and Services for both agents

## Build Images

From this directory:

```bash
docker build -t <your-registry>/router-agent:latest -f router-agent/Dockerfile .
docker build -t <your-registry>/worker-agent:latest -f worker-agent/Dockerfile .
docker push <your-registry>/router-agent:latest
docker push <your-registry>/worker-agent:latest
```

Update the image names in `k8s/agents.yaml` before applying.

## Deploy

```bash
kubectl create namespace docs-agent-demo
kubectl apply -f k8s/agents.yaml
```

## Test

Port-forward the router service:

```bash
kubectl -n docs-agent-demo port-forward svc/router-agent 8080:8000
```

Send a request:

```bash
curl -X POST http://127.0.0.1:8080/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"hello from router"}'
```

Expected response shape:

```json
{
  "router_pod": "router-agent-xxxxx",
  "worker_response": {
    "worker_pod": "worker-agent-yyyyy",
    "received_message": "hello from router",
    "processed_message": "Worker processed: HELLO FROM ROUTER"
  }
}
```

## Why this is useful

This is the smallest possible pattern you can use to explain:

- pod-to-pod communication
- service discovery in Kubernetes
- how one agent can delegate work to another agent

You can later extend this into:

- tool-calling agents
- Kagent-based agents
- MCP-connected agents
- agents backed by vector search or LLMs
