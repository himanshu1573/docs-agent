# Category 10: Cross-Component Integration & Comparison

These questions require reasoning across multiple files and understanding how components interact.

---

### Q136: Compare the three different server implementations. What are the pros/cons of each?

- **Category**: Cross-Component
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py`, `server-https/app.py`, `kagent-feast-mcp/mcp-server/server.py`
- **Ground Truth Answer**:

| Aspect | WebSocket Server | HTTPS Server | MCP Server |
|--------|-----------------|--------------|------------|
| Framework | websockets lib | FastAPI | FastMCP |
| Protocol | WebSocket (ws://) | HTTP/SSE | HTTP (MCP protocol) |
| Streaming | Native bidirectional | SSE (text/event-stream) | Via MCP transport |
| Non-streaming | N/A | JSON response | N/A |
| Milvus client | connections.connect | connections.connect | MilvusClient |
| Collection | docs_rag | docs_rag | kubeflow_docs_docs_rag |
| Auth | None | None | root/Milvus |
| Connection | Per-request | Per-request | Lazy singleton |
| Dockerfile Python | 3.11-slim | 3.11-slim | 3.10-slim |
| Non-root user | Yes (UID 1000) | Yes (UID 1000) | No |
| Model caching | Pre-built volume | No cache config | Baked into image |
| API docs | None | Auto OpenAPI | None |

- **Key Assertions**:
  - THREE distinct server implementations
  - Different Python versions: 3.11 vs 3.10
  - Different collection names
  - Different Milvus client patterns
  - Only HTTPS has auto-generated API docs
  - Only MCP pre-bakes the model into the Docker image
- **Hallucination Traps**: They are NOT identical. The MCP server uses a totally different Milvus client. Collection names DIFFER.

---

### Q137: What is the complete end-to-end data flow from user question to response?

- **Category**: Cross-Component
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: All server and pipeline files
- **Ground Truth Answer**:
1. **User sends message** → WebSocket JSON `{"message": "..."}` or HTTP POST to `/chat`
2. **Server constructs payload** → System prompt + user message → sent to KServe endpoint
3. **LLM reasoning** → KServe vLLM processes the request with TOOLS definition
4. **Tool call decision** → LLM may emit `finish_reason: "tool_calls"` with `search_kubeflow_docs`
5. **Query embedding** → `SentenceTransformer('all-mpnet-base-v2')` encodes the refined query → 768-dim vector
6. **Milvus search** → COSINE similarity search with nprobe=32 on `docs_rag` collection
7. **Results formatting** → Top-k hits formatted with file_path, content_text (400 chars), citation_url, similarity score
8. **Follow-up to LLM** → Tool result appended to messages (WITHOUT tools in payload), max_tokens=1000
9. **Final synthesis** → LLM generates natural language answer using retrieved context
10. **Response delivery** → Streamed back to client as JSON messages (type: content → citations → done)
- **Key Assertions**:
  - 10 steps in the flow
  - LLM decides whether to use tool (NOT every request)
  - Query is REFINED by LLM before search
  - Follow-up removes tools from payload
  - Response includes both answer and citations
  - Content truncated to 400 chars in search results
- **Hallucination Traps**: Not every request triggers a tool call. The follow-up has NO tools. The LLM refines the query.

---

### Q138: How do the environment configurations differ between deployment.yaml files?

- **Category**: Cross-Component
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/deployment.yaml`, `server-https/deployment.yaml`, `kagent-feast-mcp/manifests/mcp-server/mcp-server.yaml`
- **Ground Truth Answer**:

**WS Proxy** (`server/deployment.yaml`):
```yaml
env: KSERVE_URL, MODEL, PORT, PYTHONUNBUFFERED, HF_HOME, TRANSFORMERS_CACHE, SENTENCE_TRANSFORMERS_HOME, XDG_CACHE_HOME
resources: 300m-1500m CPU, 1Gi-2Gi mem, 4Gi-8Gi ephem
volumes: hf-cache (5Gi emptyDir)
securityContext: runAsNonRoot, runAsUser:1000, drop ALL
```

**HTTPS API** (`server-https/deployment.yaml`):
```yaml
env: PORT, PYTHONUNBUFFERED
resources: 200m-1000m CPU, 512Mi-1Gi mem, 2Gi-4Gi ephem
volumes: none
securityContext: runAsNonRoot, runAsUser:1000, drop ALL
```

**MCP Server** (`mcp-server.yaml`):
```yaml
env: PORT, PYTHONUNBUFFERED
resources: 500m-1 CPU, 1Gi-2Gi mem
volumes: none
securityContext: none specified
```
- **Key Assertions**:
  - WS has most env vars (8), HTTPS and MCP have fewest (2)
  - WS is the only one with volumes and ephemeral storage
  - MCP has NO security context
  - WS has highest CPU limit (1500m)
  - MCP has higher CPU request (500m) than HTTPS (200m)
  - Only WS has KSERVE_URL and MODEL env vars in the manifest
- **Hallucination Traps**: HTTPS deployment does NOT set KSERVE_URL (only PORT and PYTHONUNBUFFERED). MCP has NO security context.

---

### Q139: What are all the Kubernetes resource types used across the entire project?

- **Category**: Cross-Component
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: All YAML manifests
- **Ground Truth Answer**: Complete list of K8s resource types:
1. **Deployment** (apps/v1) — ws-proxy, https-api, mcp-kubeflow-docs
2. **Service** (v1) — ws-proxy, https-api, mcp-kubeflow-docs
3. **Pod** (v1) — milvus-standalone-final (with multi-container sidecar)
4. **VirtualService** (networking.istio.io/v1beta1) — https-api-vs
5. **AuthorizationPolicy** (security.istio.io/?) — 3 Milvus policies
6. **InferenceService** (serving.kserve.io/v1beta1) — LLM serving
7. **ServingRuntime** (serving.kserve.io/v1alpha1) — LLM runtime config
8. **Secret** (v1) — kagent-groq, huggingface-secret
9. **ModelConfig** (kagent.dev/v1alpha2) — groq-llama
10. **RemoteMCPServer** (kagent.dev/v1alpha2) — kubeflow-docs-mcp
11. **Agent** (kagent.dev/v1alpha2) — kubeflow-docs-agent
12. **Role/RoleBinding** (rbac.authorization.k8s.io) — milvus-access
- **Key Assertions**:
  - 12+ distinct resource types
  - Three custom API groups: serving.kserve.io, kagent.dev, networking.istio.io
  - Milvus is a Pod (NOT a Deployment)
  - KServe uses TWO different API versions (v1alpha1 and v1beta1)
  - kagent has THREE custom CRD types
- **Hallucination Traps**: Milvus manifest is a Pod, NOT a Deployment. KServe uses two DIFFERENT API versions for different resources.

---

### Q140: How does data flow through the incremental update pipeline differently from the full pipeline?

- **Category**: Cross-Component
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/kubeflow-pipeline.py`, `pipelines/incremental-pipeline.py`
- **Ground Truth Answer**:
**Full Pipeline (3 sequential steps)**:
```
download_github_directory → chunk_and_embed → store_milvus
   (recursive crawl)     (clean+split+embed)  (DROP+recreate)
```

**Incremental Pipeline (4 steps, partially parallel)**:
```
delete_old_vectors ──────────────────────┐
                                         │ .after()
download_specific_files → chunk_and_embed_incremental → store_milvus_incremental
   (direct file fetch)    (same cleaning)               (INSERT only)
```
Key differences:
- Full: 3 steps, all sequential. Incremental: 4 steps, delete‖download in parallel
- Full: drops collection. Incremental: preserves collection, deletes specific vectors
- Full: chunk_size=1000. Incremental: chunk_size=1200
- Full: download by directory. Incremental: download by file list (JSON)
- Full: `store_milvus`. Incremental: `store_milvus_incremental` (creates IF not exists)
- **Key Assertions**:
  - Full has 3 tasks, incremental has 4
  - Incremental has parallel execution (delete‖download)
  - Full drops entire collection
  - Incremental preserves and updates
  - Different chunk_size defaults
  - Different component functions for each step
- **Hallucination Traps**: Incremental has ONE MORE component than full. Delete and download are PARALLEL in incremental. The chunk sizes DIFFER.

---

### Q141: What are all the ports used across the entire system?

- **Category**: Cross-Component
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: All manifests
- **Ground Truth Answer**:
| Port | Service | Protocol | Used By |
|------|---------|----------|---------|
| 8000 | API Servers & MCP | HTTP/WS | ws-proxy, https-api, mcp-kubeflow-docs |
| 80 | K8s Services | HTTP | ws-proxy service, https-api service |
| 19530 | Milvus gRPC | gRPC | Milvus standalone |
| 9091 | Milvus Health | HTTP | Milvus health check |
| 2379 | etcd Client | gRPC | etcd (Milvus metadata) |
| 2380 | etcd Peer | gRPC | etcd peer communication |
| 9000 | MinIO S3 | HTTP | MinIO (Milvus object storage) |
| 9001 | MinIO Console | HTTP | MinIO admin console |
| 8080 | kagent UI | HTTP | kagent UI service |
- **Key Assertions**:
  - 9 unique ports across the system
  - 8000 is the most reused port (3 services)
  - Milvus has TWO ports: 19530 (API) + 9091 (health)
  - etcd has TWO ports: 2379 (client) + 2380 (peer)
  - MinIO has TWO ports: 9000 (S3) + 9001 (console)
  - kagent UI is on 8080
- **Hallucination Traps**: Milvus gRPC is 19530, NOT 9530. MinIO console is 9001, NOT 8001.

---

### Q142: What authentication methods exist across the system?

- **Category**: Cross-Component
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: All configuration files
- **Ground Truth Answer**:
1. **HuggingFace Model Access**: Kubernetes Secret `huggingface-secret` with HF_TOKEN, used by KServe InferenceService
2. **GitHub API**: Optional `github_token` parameter in pipelines (empty by default), used for higher rate limits
3. **Milvus (MCP Server only)**: User `root`, Password `Milvus` via MilvusClient
4. **Milvus (API Servers)**: No authentication (connections.connect without credentials)
5. **Groq LLM API**: Kubernetes Secret `kagent-groq` with GROQ_API_KEY, referenced by kagent ModelConfig
6. **MinIO (Milvus storage)**: Default credentials `minioadmin/minioadmin` in Milvus pod env vars

No end-user authentication is currently implemented — this is planned via OAuth2 proxy.
- **Key Assertions**:
  - 6 different auth contexts
  - HuggingFace uses K8s Secret
  - GitHub token is OPTIONAL
  - Milvus auth is INCONSISTENT: MCP has auth, API servers don't
  - MinIO uses default credentials (security concern)
  - No end-user auth (planned future)
- **Hallucination Traps**: There is NO end-user auth currently. MinIO credentials are DEFAULT (minioadmin). Milvus auth is INCONSISTENT across components.

---

### Q143: What are all the data serialization formats used in the system?

- **Category**: Cross-Component
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: All source files
- **Ground Truth Answer**:
1. **JSONL** — Pipeline inter-component data (one JSON per line in dsl.Dataset files)
2. **JSON** — WebSocket messages, API requests/responses, tool call arguments
3. **SSE** (Server-Sent Events) — HTTPS streaming format (`data: {json}\n\n`)
4. **YAML** — Kubernetes manifests, compiled KFP pipelines
5. **Base64** — GitHub API file content encoding
6. **Float vectors** — 768-dimensional embedding arrays (list of floats)
- **Key Assertions**:
  - JSONL for pipeline data transfer (NOT CSV/Parquet)
  - SSE format: `data: ` prefix with JSON payload
  - GitHub uses base64 for file content
  - Pipeline compiled output is YAML
  - Embeddings stored as list of floats (NOT numpy arrays)
- **Hallucination Traps**: Pipeline data is JSONL, NOT Parquet or Arrow. Embeddings are Python lists, NOT numpy arrays (converted via `.tolist()`).

---

### Q144: How many times is the SentenceTransformer model loaded across the architecture?

- **Category**: Cross-Component
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py`, `server-https/app.py`, `kagent-feast-mcp/mcp-server/server.py`, pipeline files
- **Ground Truth Answer**: The SentenceTransformer model is loaded in DIFFERENT ways:
1. **WebSocket server**: Loaded EVERY search call inside `milvus_search()` — NOT cached
2. **HTTPS server**: Same pattern — loaded EVERY search call — NOT cached
3. **MCP server**: Loaded ONCE lazily via `_init()` global singleton — CACHED
4. **Pipeline chunk_and_embed**: Loaded ONCE per pipeline run
5. **Pipeline chunk_and_embed_incremental**: Loaded ONCE per pipeline run

This means in production, the API servers re-load the ~400MB model on every single search request (performance concern), while the MCP server loads it once.
- **Key Assertions**:
  - API servers: model loaded EVERY request (inefficient)
  - MCP server: model loaded ONCE (lazy singleton)
  - Pipeline: model loaded once per run
  - Same model in all: all-mpnet-base-v2
  - Performance issue: API servers should cache the model
- **Hallucination Traps**: The API servers do NOT cache the model — this is a known performance issue. The MCP server DOES cache via `_init()`.

---

### Q145: What are all the Python base images used across the project?

- **Category**: Cross-Component
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: All Dockerfiles and pipeline component definitions
- **Ground Truth Answer**:
| Image | Used By | Purpose |
|-------|---------|---------|
| `python:3.11-slim` | server/Dockerfile | WebSocket API container |
| `python:3.11-slim` | server-https/Dockerfile | HTTPS API container |
| `python:3.10-slim` | mcp-server/Dockerfile | MCP server container |
| `python:3.9` | download_github_directory component | Pipeline: download docs |
| `python:3.9` | download_specific_files component | Pipeline: incremental download |
| `python:3.9` | delete_old_vectors component | Pipeline: vector cleanup |
| `python:3.9` | store_milvus component | Pipeline: Milvus storage |
| `python:3.9` | store_milvus_incremental component | Pipeline: incremental store |
| `pytorch/pytorch:2.3.0-cuda12.1-cudnn8-runtime` | chunk_and_embed components | Pipeline: GPU embedding |
- **Key Assertions**:
  - THREE different Python versions: 3.9, 3.10, 3.11
  - Servers use latest (3.10/3.11)
  - Pipeline components mostly use 3.9
  - Only chunk_and_embed uses GPU image (PyTorch CUDA)
  - PyTorch version: 2.3.0, CUDA 12.1
- **Hallucination Traps**: Three DIFFERENT Python versions across the project. MCP uses 3.10 (NOT 3.11 like other servers). Pipeline uses 3.9 (NOT 3.11).

---

### Q146: What naming inconsistencies exist across the codebase?

- **Category**: Cross-Component
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: Multiple files
- **Ground Truth Answer**: Several naming inconsistencies:
1. **Milvus host**: Server default `my-release-milvus.docs-agent.svc...` vs Pipeline default `milvus-standalone-final.docs-agent.svc...` vs MCP `milvus.<NAMESPACE>.svc...`
2. **Collection name**: Servers use `docs_rag` vs MCP uses `kubeflow_docs_docs_rag`
3. **embedding field**: Intermediate JSONL uses `embedding` key, Milvus schema uses `vector` field
4. **Python version**: 3.9 (pipelines), 3.10 (MCP), 3.11 (servers)
5. **Milvus client**: `connections.connect()` + `Collection()` (servers) vs `MilvusClient()` (MCP)
6. **chunk_size**: Full pipeline=1000, Incremental=1200
- **Key Assertions**:
  - AT LEAST 6 naming/config inconsistencies
  - Milvus host has THREE different defaults
  - Collection names differ between server and MCP
  - Embedding/vector key rename
  - These could cause deployment issues if not aligned
- **Hallucination Traps**: These are REAL inconsistencies in the codebase, NOT design choices. They could cause bugs if components are deployed with defaults.

---

### Q147: How would you run the complete system locally for development?

- **Category**: Cross-Component
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: README.md, requirements files, all app.py files
- **Ground Truth Answer**: Approximate local setup:
```bash
# 1. Start Milvus locally
docker run -d --name milvus -p 19530:19530 -p 9091:9091 milvusdb/milvus:v2.3.4 standalone

# 2. Install server dependencies
cd server
pip install -r requirements.txt

# 3. Set environment variables
export KSERVE_URL="http://localhost:11434/v1/chat/completions"  # Or any OpenAI-compatible endpoint
export MODEL="llama3.1-8B"
export MILVUS_HOST="localhost"
export MILVUS_PORT="19530"
export MILVUS_COLLECTION="docs_rag"

# 4. Run pipeline to populate data
cd ../pipelines
pip install -r requirements.txt
# Modify pipeline to point to local Milvus and run

# 5. Start the server
cd ../server
python app.py
```
- **Key Assertions**:
  - Milvus can run standalone in Docker
  - Need an OpenAI-compatible LLM endpoint locally
  - Must override env vars for local addresses
  - Pipeline must run first to populate collection
  - No Kubernetes needed for basic local development
- **Hallucination Traps**: The system CAN run locally without Kubernetes. You need to populate Milvus BEFORE the server works. An OpenAI-compatible LLM endpoint is needed (could use Ollama).

---

### Q148: What is the complete list of external service dependencies?

- **Category**: Cross-Component
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: All source files
- **Ground Truth Answer**:
1. **GitHub API** (`api.github.com`) — Fetching documentation content and issues
2. **KServe/vLLM endpoint** — LLM inference (internal K8s service)
3. **Milvus** — Vector storage and search (internal K8s service)
4. **etcd** — Milvus metadata storage (sidecar container)
5. **MinIO** — Milvus object storage (sidecar container)
6. **Groq API** (`api.groq.com`) — LLM inference for kagent setup
7. **HuggingFace Hub** — Model download (during build/initialization)
8. **PyPI** — Package installation (during build)
9. **Docker Hub** — Container image registry
10. **GitHub Container Registry** (ghcr.io) — kagent Helm charts
- **Key Assertions**:
  - 10 external dependencies
  - GitHub API is the ONLY external runtime dependency for pipelines
  - Groq is only for kagent (NOT the standalone servers)
  - HuggingFace is build-time, NOT runtime (for MCP, model baked in)
  - etcd and MinIO are sidecars, NOT separate services
- **Hallucination Traps**: Groq is only used by kagent. HuggingFace is mostly BUILD-time. etcd/MinIO are sidecars, NOT independent services.

---

### Q149: How does the system handle concurrent requests?

- **Category**: Cross-Component
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py`, `server-https/app.py`
- **Ground Truth Answer**: 
**WebSocket server**: Uses asyncio for concurrent connections. Each connection triggers `handle_websocket()` coroutine. The `serve()` function handles multiple WebSocket connections concurrently via Python's event loop. Milvus connections are per-request (connect→search→disconnect), which avoids connection sharing issues.

**HTTPS server**: FastAPI with uvicorn handles concurrent requests natively via ASGI. Default uvicorn workers: 1 (single process). Async generators (`stream_llm_response`) handle streaming concurrently. The `httpx.AsyncClient` is created per-request within `stream_llm_response`.

**MCP server**: FastMCP handles concurrency through its own transport layer (streamable-http). Milvus client is a shared singleton (potential concurrency issue).
- **Key Assertions**:
  - WebSocket: asyncio coroutines for concurrency
  - HTTPS: FastAPI/uvicorn ASGI (async by default)
  - httpx client created PER REQUEST (not shared)
  - Milvus connect/disconnect per request in servers
  - MCP has shared Milvus client (potential issue)
  - Replicas=1 in all deployments (single pod)
- **Hallucination Traps**: All deployments are replicas=1 (NOT scalable by default). MCP's shared client could have concurrency issues. httpx is NOT pooled.

---

### Q150: What would break if you changed the embedding model from all-mpnet-base-v2 to all-MiniLM-L6-v2?

- **Category**: Cross-Component
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py`, `pipelines/kubeflow-pipeline.py`, `kagent-feast-mcp/mcp-server/server.py`
- **Ground Truth Answer**: Changing the embedding model would break the system because:
1. **Dimension mismatch**: all-MiniLM-L6-v2 produces 384-dim vectors, but the Milvus schema expects 768-dim. Insert and search would fail with dimension errors.
2. **Semantic drift**: Existing indexed documents would have incompatible embeddings. Old vectors (mpnet) and new queries (MiniLM) would not compute meaningful similarity.
3. **Must change EVERYWHERE**: Pipeline embedding code, server search code, AND MCP server code. At minimum 4 files:
   - `pipelines/kubeflow-pipeline.py` (embedding generation)
   - `pipelines/incremental-pipeline.py` (incremental embedding)
   - `server/app.py` and `server-https/app.py` (query embedding)
   - `kagent-feast-mcp/mcp-server/server.py` (MCP query embedding)
4. **Must re-index**: The entire Milvus collection must be re-created with dim=384 schema, and ALL documents re-processed through the full pipeline.
- **Key Assertions**:
  - Vector dimension changes from 768 to 384
  - Schema must be recreated (NOT just config change)
  - ALL existing data must be re-indexed
  - At least 4-5 files must be updated
  - Old and new embeddings are INCOMPATIBLE
  - MCP server's collection name may also need updating
- **Hallucination Traps**: You can NOT just swap the model name. It's NOT a drop-in replacement. The entire collection must be DESTROYED and REBUILT.
