# Category 8: Setup, Configuration & Deployment How-Tos

These questions test step-by-step deployment knowledge, configuration details, and practical "how-do-I" scenarios.

---

### Q106: How do you set up the complete docs-agent system from scratch? List all steps in order.

- **Category**: Setup
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `README.md`, `kagent-feast-mcp/README.md`
- **Ground Truth Answer**: Complete setup order:
1. Deploy Milvus Vector Database via Helm (standalone mode, disable Pulsar, disable Istio sidecar)
2. Verify Milvus with `pymilvus` connection test
3. Create HuggingFace secret: `kubectl create secret generic huggingface-secret --from-literal=token=<TOKEN> -n docs-agent`
4. Deploy KServe ServingRuntime (`manifests/serving-runtime.yaml`)
5. Deploy KServe InferenceService (`manifests/inference-service.yaml`)
6. Create RBAC role and binding for KFP→Milvus access
7. Run the KFP pipeline to ingest documentation (`python pipelines/kubeflow-pipeline.py`, upload YAML, create run)
8. Build and push WebSocket or HTTPS API Docker image
9. Deploy the API server (`kubectl apply -f server/deployment.yaml` and `service.yaml`)
10. (Optional) Apply VirtualService for Istio routing
- **Key Assertions**:
  - Milvus FIRST, before anything else
  - HuggingFace secret needed BEFORE InferenceService
  - RBAC needed BEFORE running pipeline
  - Pipeline runs BEFORE API server deployment
  - At least 10 distinct steps
- **Hallucination Traps**: The HuggingFace secret is NOT auto-created. RBAC must be set up BEFORE the pipeline can access Milvus.

---

### Q107: How do you build and deploy the WebSocket API Docker image?

- **Category**: Setup
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/Dockerfile`, `server/deployment.yaml`
- **Ground Truth Answer**:
```bash
# Build the image
cd docs-agent/server
docker build -t <YOUR_DOCKERHUB_USERNAME>/ws-proxy:latest .

# Push to registry
docker push <YOUR_DOCKERHUB_USERNAME>/ws-proxy:latest

# Update deployment.yaml with your image
# Replace <YOUR_DOCKERHUB_USERNAME> in deployment.yaml

# Deploy
kubectl apply -f deployment.yaml -n docs-agent
kubectl apply -f service.yaml -n docs-agent
```
The Dockerfile uses `python:3.11-slim`, creates a non-root user `appuser` (UID 1000), installs requirements, sets up cache directories for HuggingFace models, and runs `python -u app.py`.
- **Key Assertions**:
  - Image name convention: `ws-proxy:latest`
  - Must update `<YOUR_DOCKERHUB_USERNAME>` in deployment.yaml
  - Dockerfile creates appuser with UID 1000
  - Uses `python -u` flag for unbuffered output
  - Cache directories pre-created in Dockerfile
- **Hallucination Traps**: Must manually update the image reference in deployment.yaml. The `-u` flag is for unbuffered output, NOT for user mode.

---

### Q108: How do you configure the system to use a different LLM model?

- **Category**: Configuration
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py`, `manifests/inference-service.yaml`
- **Ground Truth Answer**: Two places must be updated:
1. **KServe InferenceService** (`manifests/inference-service.yaml`): Change `--model_name=<new_name>` and `--model_id=<huggingface_id>`. Adjust `--max-model-len` and `--gpu-memory-utilization` based on model size. Update tool call parser if model doesn't support Llama format.
2. **API Server**: Set the `MODEL` environment variable to match the new `model_name`. This can be set via:
   - `server/deployment.yaml`: `env.MODEL.value`
   - Or environment variable: `export MODEL=<new_name>`
   
The `KSERVE_URL` stays the same unless the InferenceService name changes.
- **Key Assertions**:
  - Two places: InferenceService args + API env var
  - MODEL env var must match `--model_name` arg
  - Tool call parser may need updating for non-Llama models
  - GPU memory may need adjustment for larger models
- **Hallucination Traps**: Changing just the env var is NOT enough — the InferenceService must also be updated. The model_name is the SERVING name, model_id is the HuggingFace ID.

---

### Q109: How do you add a new GitHub repository to the RAG pipeline?

- **Category**: Configuration
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/kubeflow-pipeline.py`
- **Ground Truth Answer**: Create a new pipeline run with different parameters:
```python
# Option 1: Modify defaults in kubeflow-pipeline.py
@dsl.pipeline(name="github-rag")
def github_rag_pipeline(
    repo_owner: str = "kubeflow",      # Change owner
    repo_name: str = "manifests",       # Change repo
    directory_path: str = "apps",       # Change directory
    base_url: str = "https://github.com/kubeflow/manifests",  # Change citation URL
    ...
):

# Option 2: Pass parameters at runtime in KFP UI
# When creating a run in the KFP dashboard, override parameters
```
For GitHub issues, use the `download_github_issues` component with:
```python
repos = "kubeflow/kubeflow,kubeflow/pipelines"  # comma-separated
labels = "kind/bug,kind/question"
state = "all"
max_issues_per_repo = 100
```
- **Key Assertions**:
  - Change repo_owner, repo_name, directory_path, base_url
  - Can override at runtime via KFP UI
  - GitHub issues component supports comma-separated repos
  - Issues can be filtered by labels and state
  - Must recompile pipeline if changing defaults
- **Hallucination Traps**: You can't just add repos without rerunning the pipeline. The pipeline processes ONE repo per run (not multiple docs repos).

---

### Q110: How do you verify the Milvus collection after pipeline execution?

- **Category**: Setup
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/README.md`
- **Ground Truth Answer**:
```python
from pymilvus import connections, Collection

connections.connect("default", host="your-milvus-host", port="19530")
collection = Collection("docs_rag")

# Check total count
print(f"Total vectors: {collection.num_entities}")

# Check specific file
file_id = "website:content/en/docs/your-file.md"
results = collection.query(
    expr=f'file_unique_id == "{file_id}"',
    output_fields=["chunk_index", "last_updated"]
)
print(f"Chunks for {file_id}: {len(results)}")
```
- **Key Assertions**:
  - file_unique_id format: `{repo_name}:{file_path}`
  - Uses collection.num_entities for total count
  - Query by file_unique_id expression
  - Output fields include chunk_index and last_updated
- **Hallucination Traps**: file_unique_id is NOT just the filename — it includes the repo name prefix. Uses collection.query (NOT collection.search) for metadata queries.

---

### Q111: How do you configure Istio routing for the HTTPS API?

- **Category**: Configuration
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `server-https/virtualservice.yaml`
- **Ground Truth Answer**:
```yaml
apiVersion: networking.istio.io/v1beta1
kind: VirtualService
metadata:
  name: https-api-vs
  namespace: docs-agent
spec:
  gateways:
  - kubeflow/kubeflow-gateway
  hosts:
  - '*'
  http:
  - match:
    - uri:
        exact: /api/agent
    rewrite:
      uri: /
    route:
    - destination:
        host: https-api.docs-agent.svc.cluster.local
        port:
          number: 80
    timeout: 0s
```
Apply with: `kubectl apply -f server-https/virtualservice.yaml -n docs-agent`
- **Key Assertions**:
  - Gateway: `kubeflow/kubeflow-gateway` (shared gateway)
  - Path: `/api/agent` → rewritten to `/`
  - Destination is the service FQDN
  - Port 80 (service port, NOT container port 8000)
  - Timeout 0s means unlimited
- **Hallucination Traps**: The external path is `/api/agent`, NOT `/chat`. Destination port is 80 (service), NOT 8000 (container).

---

### Q112: How do you set up the MCP server for kagent integration?

- **Category**: Setup
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `kagent-feast-mcp/mcp-server/server.py`, `kagent-feast-mcp/manifests/mcp-server/mcp-server.yaml`
- **Ground Truth Answer**:
1. Build and push the MCP image:
```bash
cd kagent-feast-mcp/mcp-server
docker build -t <USERNAME>/mcp-kubeflow-docs:latest .
docker push <USERNAME>/mcp-kubeflow-docs:latest
```
2. The MCP server uses FastMCP with streamable-http transport:
```python
mcp = FastMCP("Kubeflow Docs MCP Server")
mcp.run(transport="streamable-http", host="0.0.0.0", port=PORT)
```
3. Deploy with manifest:
```bash
kubectl apply -f manifests/mcp-server/mcp-server.yaml
```
4. The manifest creates both Deployment and Service. MCP server resources: 500m-1 CPU, 1-2Gi memory. Uses TCP probes (readiness: 30s delay/10s period, liveness: 60s delay/30s period).
- **Key Assertions**:
  - Uses FastMCP (NOT custom HTTP server)
  - Transport: "streamable-http"
  - Pre-downloads embedding model at build time
  - Resources: 500m/1Gi requests, 1/2Gi limits
  - Uses TCP probes (NOT HTTP probes like the API servers)
  - Liveness delay is 60s (longer than readiness at 30s)
- **Hallucination Traps**: MCP uses TCP probes, NOT HTTP `/health` probes. Model is pre-downloaded at BUILD time, NOT runtime.

---

### Q113: How do you compile and run the incremental pipeline with changed files?

- **Category**: Setup
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/incremental-pipeline.py`, `pipelines/README.md`
- **Ground Truth Answer**:
```python
import json
import kfp

# Define changed files
changed_files = [
    "content/en/docs/started/getting-started.md",
    "content/en/docs/components/pipelines/overview.md"
]
changed_files_json = json.dumps(changed_files)

# Compile
kfp.compiler.Compiler().compile(
    pipeline_func=github_rag_incremental_pipeline,
    package_path="github_rag_incremental_pipeline.yaml"
)

# Upload to KFP dashboard and create a run with parameters:
# changed_files = '["content/en/docs/started/getting-started.md", ...]'
```
Or integrate with Git:
```python
import subprocess
cmd = ["git", "diff", "--name-only", "HEAD~1", "HEAD"]
result = subprocess.run(cmd, capture_output=True, text=True)
doc_files = [f for f in result.stdout.split('\n') if f.endswith(('.md', '.html'))]
changed_files_json = json.dumps(doc_files)
```
- **Key Assertions**:
  - changed_files must be a JSON STRING (not a list)
  - Compile first, then upload YAML to KFP UI
  - Git integration uses `git diff --name-only`
  - Filters for .md and .html only
  - The pipeline handles delete→download→embed→store in order
- **Hallucination Traps**: The pipeline is NOT run directly from Python — it's compiled then uploaded to KFP. changed_files is a JSON string, NOT a Python list.

---

### Q114: What is the complete MCP server deployment manifest and what does each section do?

- **Category**: Configuration
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `kagent-feast-mcp/manifests/mcp-server/mcp-server.yaml`
- **Ground Truth Answer**:
```yaml
# Deployment
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mcp-kubeflow-docs
  namespace: <YOUR_NAMESPACE>
spec:
  replicas: 1
  selector:
    matchLabels:
      app: mcp-kubeflow-docs
  template:
    spec:
      containers:
        - name: mcp-server
          image: <YOUR_DOCKERHUB_USERNAME>/mcp-kubeflow-docs:latest
          ports:
            - containerPort: 8000
          env:
            - name: PORT
              value: "8000"
            - name: PYTHONUNBUFFERED
              value: "1"
          readinessProbe:
            tcpSocket:
              port: 8000
            initialDelaySeconds: 30
            periodSeconds: 10
          livenessProbe:
            tcpSocket:
              port: 8000
            initialDelaySeconds: 60
            periodSeconds: 30
          resources:
            requests: { memory: "1Gi", cpu: "500m" }
            limits: { memory: "2Gi", cpu: "1" }
---
# Service
apiVersion: v1
kind: Service
metadata:
  name: mcp-kubeflow-docs
spec:
  selector:
    app: mcp-kubeflow-docs
  ports:
    - port: 8000
      targetPort: 8000
  type: ClusterIP
```
- **Key Assertions**:
  - Pod name: mcp-kubeflow-docs
  - Container name: mcp-server (different from pod name)
  - TCP probes, NOT HTTP
  - Liveness initialDelay=60s (double the readiness=30s)
  - Service exposes port 8000 directly (NOT 80→8000 mapping)
  - No security context defined (unlike API servers)
- **Hallucination Traps**: Service port is 8000 (NOT 80). Probes are TCP (NOT HTTP). No non-root user configuration in this manifest.

---

### Q115: How do you connect to the system from a JavaScript frontend using SSE?

- **Category**: Setup
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `README.md`
- **Ground Truth Answer**:
```javascript
const response = await fetch('https://your-domain.com/chat', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'text/event-stream'
  },
  body: JSON.stringify({
    message: 'How do I create a Kubeflow pipeline?',
    stream: true
  })
});

const reader = response.body.getReader();
const decoder = new TextDecoder();

while (true) {
  const { done, value } = await reader.read();
  if (done) break;
  
  const chunk = decoder.decode(value);
  const lines = chunk.split('\n');
  
  for (const line of lines) {
    if (line.startsWith('data: ')) {
      const data = JSON.parse(line.slice(6));
      switch(data.type) {
        case 'content':
          console.log('Content:', data.content);
          break;
        case 'tool_result':
          console.log('Tool:', data.tool_name, data.content);
          break;
        case 'citations':
          console.log('Citations:', data.citations);
          break;
        case 'done':
          console.log('Response complete');
          break;
      }
    }
  }
}
```
- **Key Assertions**:
  - Uses fetch API with ReadableStream
  - Accept header: `text/event-stream`
  - SSE data prefix: `data: ` (with space)
  - Parse JSON from `line.slice(6)` (removes "data: ")
  - Four event types: content, tool_result, citations, done
  - Request body requires `message` and `stream: true`
- **Hallucination Traps**: Does NOT use EventSource API (that's for GET only). Must parse SSE manually from fetch stream. Stream is POST, NOT GET.

---

### Q116: How do you connect to the system using WebSocket from JavaScript?

- **Category**: Setup
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `README.md`
- **Ground Truth Answer**:
```javascript
const ws = new WebSocket('wss://your-domain.com:8000');

ws.onmessage = function(event) {
    const data = JSON.parse(event.data);
    switch(data.type) {
        case 'content':
            // Handle streaming content
            break;
        case 'citations':
            // Handle citations
            break;
        case 'done':
            // Handle completion
            break;
    }
};

ws.send(JSON.stringify({
    message: "How do I create a Kubeflow pipeline?"
}));
```
- **Key Assertions**:
  - Uses native WebSocket API (NOT socket.io)
  - WSS protocol (secure WebSocket)
  - Port 8000
  - Send JSON with `message` field
  - Receive JSON with `type` field
  - Message types: content, citations, done (plus system, error, tool_result)
- **Hallucination Traps**: Uses native WebSocket, NOT socket.io. Message is sent as JSON with "message" key.

---

### Q117: How do you test Milvus connectivity from Python?

- **Category**: Setup
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `README.md`
- **Ground Truth Answer**:
```python
# Test basic connectivity
from pymilvus import connections
connections.connect("default", 
    host="my-release-milvus.docs-agent.svc.cluster.local", 
    port="19530")
print("Connected to Milvus successfully!")

# Test from MCP server context (uses MilvusClient)
from pymilvus import MilvusClient
client = MilvusClient(
    uri="http://milvus.<NAMESPACE>.svc.cluster.local:19530", 
    user="root", 
    password="Milvus")
```
Two different Milvus client patterns exist in the codebase: `connections.connect()` + `Collection()` in the servers/pipelines, and `MilvusClient()` in the MCP server.
- **Key Assertions**:
  - Two client patterns: connections.connect vs MilvusClient
  - Default port: 19530
  - MCP uses MilvusClient with user/password auth
  - Servers use connections.connect without auth
  - MCP credentials: root/Milvus
- **Hallucination Traps**: Two DIFFERENT Milvus client patterns in the codebase. MCP server uses credentials, other servers do NOT.

---

### Q118: How do you configure the system prompt for the agent?

- **Category**: Configuration
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py`, `kagent-feast-mcp/manifests/kagent/setup.yaml`
- **Ground Truth Answer**: The system prompt exists in THREE places:
1. **WebSocket server**: `SYSTEM_PROMPT` constant in `server/app.py` (line 26)
2. **HTTPS server**: `SYSTEM_PROMPT` constant in `server-https/app.py` (line 26)
3. **kagent Agent CRD**: `systemMessage` field in `manifests/kagent/setup.yaml`

All three contain the SAME prompt content. To change the prompt:
- For servers: edit the `SYSTEM_PROMPT` string in `app.py` and rebuild the Docker image
- For kagent: edit the `systemMessage` in `setup.yaml` and `kubectl apply -f` the manifest

The prompt is NOT configurable via environment variable.
- **Key Assertions**:
  - Prompt exists in THREE places (two servers + kagent)
  - All three are identical content
  - Servers: hardcoded in Python code
  - kagent: defined in YAML manifest
  - NOT configurable via env var (requires code change or manifest update)
- **Hallucination Traps**: The prompt is NOT loaded from a file or env var. Changing it requires either code change + rebuild OR manifest update.

---

### Q119: How do you perform a non-streaming API request using Python?

- **Category**: Setup
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `README.md`
- **Ground Truth Answer**:
```python
import requests
import json

response = requests.post(
    'https://your-domain.com/chat',
    json={
        'message': 'What is KServe?',
        'stream': False
    }
)

data = response.json()
print(f"Response: {data['response']}")
if data.get('citations'):
    print(f"Sources: {data['citations']}")
```
The non-streaming response returns JSON with two fields: `response` (string) and `citations` (list of URLs or null).
- **Key Assertions**:
  - POST to `/chat` endpoint
  - Set `stream: False` in request body
  - Response has two fields: response and citations
  - Citations can be null if none found
  - Uses standard requests library
- **Hallucination Traps**: stream must be set to False (default is True). Citations can be null, NOT always a list.

---

### Q120: How do you clean up and remove the entire docs-agent deployment?

- **Category**: Setup
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `kagent-feast-mcp/README.md`
- **Ground Truth Answer**:
```bash
# 1. Remove kagent
helm uninstall kagent -n <YOUR_NAMESPACE>
kubectl delete agent,remotemcpserver,modelconfig --all -n <YOUR_NAMESPACE>

# 2. Remove Milvus
helm uninstall milvus -n <YOUR_NAMESPACE>
kubectl delete pvc -n <YOUR_NAMESPACE> -l app.kubernetes.io/instance=milvus

# 3. Remove MCP server
kubectl delete -f manifests/mcp-server/mcp-server.yaml

# 4. Remove Istio policies
kubectl delete -f manifests/istio/

# 5. Remove API servers (if deployed)
kubectl delete -f server/deployment.yaml server/service.yaml -n docs-agent
kubectl delete -f server-https/deployment.yaml server-https/service.yaml -n docs-agent

# 6. Remove KServe resources
kubectl delete -f manifests/inference-service.yaml -n docs-agent
kubectl delete -f manifests/serving-runtime.yaml -n docs-agent

# 7. Remove secrets
kubectl delete secret huggingface-secret kagent-groq -n docs-agent
```
- **Key Assertions**:
  - Must explicitly delete PVCs (NOT auto-removed)
  - Must delete CRDs separately (agent, remotemcpserver, modelconfig)
  - Istio policies must be removed
  - Secrets must be manually deleted
  - Order matters: kagent first, then Milvus, then infra
- **Hallucination Traps**: PVCs are NOT auto-removed by Helm uninstall. Secrets remain after deployment deletion.
