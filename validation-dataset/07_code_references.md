# Category 7: Code References & Initialization

These questions test understanding of the actual code, its initialization patterns, imports, and function signatures. Every answer includes exact code references.

---

### Q91: How do you initialize the Milvus search in the WebSocket server? Provide the exact code.

- **Category**: Code Reference
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py` (lines 68-111)
- **Ground Truth Answer**: The `milvus_search` function initializes a connection per call:
```python
def milvus_search(query: str, top_k: int = 5) -> Dict[str, Any]:
    try:
        connections.connect(alias="default", host=MILVUS_HOST, port=MILVUS_PORT)
        collection = Collection(MILVUS_COLLECTION)
        collection.load()
        encoder = SentenceTransformer(EMBEDDING_MODEL)
        query_vec = encoder.encode(query).tolist()
        search_params = {"metric_type": "COSINE", "params": {"nprobe": 32}}
        results = collection.search(
            data=[query_vec],
            anns_field=MILVUS_VECTOR_FIELD,
            param=search_params,
            limit=int(top_k),
            output_fields=["file_path", "content_text", "citation_url"],
        )
```
The function connects, loads the collection, creates a SentenceTransformer encoder, encodes the query, then performs a COSINE similarity search with nprobe=32.
- **Key Assertions**:
  - Uses `connections.connect()` with alias "default"
  - Loads collection with `collection.load()`
  - Creates `SentenceTransformer` encoder every call
  - `anns_field` is "vector"
  - `output_fields` are: file_path, content_text, citation_url
  - Search params: COSINE metric, nprobe=32
- **Hallucination Traps**: SentenceTransformer is re-created every call (NOT cached globally). The anns_field is `MILVUS_VECTOR_FIELD` which defaults to "vector".

---

### Q92: What are the exact Python imports required for the WebSocket server?

- **Category**: Code Reference
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py` (lines 1-11)
- **Ground Truth Answer**: The exact imports are:
```python
import os
import json
import asyncio
import httpx
import websockets
from websockets.server import serve
from websockets.exceptions import ConnectionClosedError
import logging
from typing import Dict, Any, List
from sentence_transformers import SentenceTransformer
from pymilvus import connections, Collection
```
- **Key Assertions**:
  - Uses `httpx` for async HTTP (NOT `aiohttp` or `requests`)
  - Uses `websockets` library (NOT `socket.io`)
  - Imports `ConnectionClosedError` specifically
  - Uses `serve` from `websockets.server`
  - `pymilvus` imports: `connections` and `Collection` only
- **Hallucination Traps**: Does NOT import `aiohttp`. Does NOT import `FastAPI`. Does NOT use `socket.io`.

---

### Q93: What are the exact Python imports required for the HTTPS API server?

- **Category**: Code Reference
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `server-https/app.py` (lines 1-11)
- **Ground Truth Answer**: The exact imports are:
```python
import os
import json
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
from typing import Dict, Any, List, Optional, AsyncGenerator
from sentence_transformers import SentenceTransformer
from pymilvus import connections, Collection
```
- **Key Assertions**:
  - Uses `FastAPI` with `HTTPException`
  - Uses `StreamingResponse` for SSE
  - Uses `CORSMiddleware`
  - Uses `pydantic.BaseModel` for request validation
  - Uses `uvicorn` as ASGI server
  - Includes `AsyncGenerator` in typing imports
- **Hallucination Traps**: Does NOT import `websockets`. Does NOT use `Flask`. Uses `httpx` NOT `requests`.

---

### Q94: How is the FastAPI app initialized with CORS? Provide exact code.

- **Category**: Code Reference
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `server-https/app.py` (lines 99-112)
- **Ground Truth Answer**:
```python
app = FastAPI(title="Kubeflow Docs API Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str
    stream: Optional[bool] = True
```
The app title is "Kubeflow Docs API Service" version "1.0.0". CORS allows all origins, credentials, methods, and headers. The `ChatRequest` model has two fields: `message` (required string) and `stream` (optional bool, defaults to True).
- **Key Assertions**:
  - App title: "Kubeflow Docs API Service"
  - Version: "1.0.0"
  - All CORS settings are permissive (["*"])
  - ChatRequest has `message: str` and `stream: Optional[bool] = True`
  - stream defaults to True (streaming by default)
- **Hallucination Traps**: Version is "1.0.0", NOT "0.1.0". Stream defaults to True, NOT False.

---

### Q95: How is the WebSocket server started? Provide the exact main() code.

- **Category**: Code Reference
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py` (lines 426-454)
- **Ground Truth Answer**:
```python
async def main():
    print("🚀 Starting Kubeflow Docs WebSocket Server")
    print(f"   Port: {PORT}")
    print(f"   LLM Service: {KSERVE_URL}")
    print(f"   Milvus: {MILVUS_HOST}:{MILVUS_PORT}")
    print(f"   Collection: {MILVUS_COLLECTION}")
    
    logging.getLogger("websockets").setLevel(logging.WARNING)
    
    async with serve(
        handle_websocket, 
        "0.0.0.0", 
        PORT,
        process_request=health_check,
        ping_interval=30,
        ping_timeout=10
    ):
        print("✅ WebSocket server is running...")
        print(f"   WebSocket: ws://localhost:{PORT}")
        print(f"   Health: http://localhost:{PORT}/health")
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())
```
- **Key Assertions**:
  - Binds to "0.0.0.0" (all interfaces)
  - Uses `process_request=health_check` for HTTP health endpoint
  - ping_interval=30, ping_timeout=10
  - `websockets` logger set to WARNING level
  - `await asyncio.Future()` to keep server running indefinitely
  - Started with `asyncio.run(main())`
- **Hallucination Traps**: Health check is NOT a separate server — it uses `process_request` hook. The server keeps running via `asyncio.Future()`, NOT a while loop.

---

### Q96: What are all the environment variable configurations? Provide exact default values.

- **Category**: Code Reference
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py` (lines 13-23)
- **Ground Truth Answer**:
```python
KSERVE_URL = os.getenv("KSERVE_URL", "http://llama.docs-agent.svc.cluster.local/openai/v1/chat/completions")
MODEL = os.getenv("MODEL", "llama3.1-8B")
PORT = int(os.getenv("PORT", "8000"))
MILVUS_HOST = os.getenv("MILVUS_HOST", "my-release-milvus.docs-agent.svc.cluster.local")
MILVUS_PORT = os.getenv("MILVUS_PORT", "19530")
MILVUS_COLLECTION = os.getenv("MILVUS_COLLECTION", "docs_rag")
MILVUS_VECTOR_FIELD = os.getenv("MILVUS_VECTOR_FIELD", "vector")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-mpnet-base-v2")
```
- **Key Assertions**:
  - 8 environment variables total
  - KSERVE_URL includes full path `/openai/v1/chat/completions`
  - MODEL is "llama3.1-8B" (the model_name, NOT model_id)
  - MILVUS_HOST default is "my-release-milvus" (NOT "milvus-standalone-final")
  - MILVUS_VECTOR_FIELD defaults to "vector"
  - PORT is cast to int
- **Hallucination Traps**: The server MILVUS_HOST default ("my-release-milvus") differs from the pipeline default ("milvus-standalone-final"). MODEL is the serving name, NOT the HuggingFace ID.

---

### Q97: How does the incremental pipeline's `delete_old_vectors` component work? Provide exact code.

- **Category**: Code Reference
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/incremental-pipeline.py` (lines 75-138)
- **Ground Truth Answer**:
```python
@dsl.component(
    base_image="python:3.9",
    packages_to_install=["pymilvus"]
)
def delete_old_vectors(
    file_paths: str,
    repo_name: str,
    milvus_host: str,
    milvus_port: str,
    collection_name: str
):
    # Parses file_paths JSON string
    # For each changed file, constructs: file_unique_id = f"{repo_name}:{file_path}"
    # Queries existing vectors: expr = f'file_unique_id == "{file_unique_id}"'
    # Logs the count before deletion
    # Deletes with: collection.delete(expr)
    # Calls collection.flush() after each deletion
    # Handles missing collection gracefully: "Collection might not exist yet"
```
The key behavior: it queries first to count vectors, then deletes using a Milvus boolean expression filter on `file_unique_id`. If the collection doesn't exist, it logs and continues (NOT error).
- **Key Assertions**:
  - file_unique_id format: `{repo_name}:{file_path}`
  - Uses Milvus boolean expression for deletion
  - Queries with limit=10000 to count before delete
  - Flushes after each file deletion
  - Gracefully handles missing collection
  - Only installs `pymilvus` (not sentence-transformers)
- **Hallucination Traps**: Does NOT delete by vector ID — uses expression filter. Does NOT drop the collection. Missing collection is NOT an error.

---

### Q98: How is the MCP server implemented using FastMCP? Provide exact code.

- **Category**: Code Reference
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `kagent-feast-mcp/mcp-server/server.py` (all 65 lines)
- **Ground Truth Answer**:
```python
from fastmcp import FastMCP
from pymilvus import MilvusClient
from sentence_transformers import SentenceTransformer

MILVUS_URI = "http://milvus.<YOUR_NAMESPACE>.svc.cluster.local:19530"
MILVUS_USER = "root"
MILVUS_PASSWORD = "Milvus"
COLLECTION_NAME = "kubeflow_docs_docs_rag"
EMBEDDING_MODEL = "sentence-transformers/all-mpnet-base-v2"
PORT = 8000

mcp = FastMCP("Kubeflow Docs MCP Server")
model: SentenceTransformer = None
client: MilvusClient = None

def _init():
    global model, client
    if model is None:
        model = SentenceTransformer(EMBEDDING_MODEL)
    if client is None:
        client = MilvusClient(uri=MILVUS_URI, user=MILVUS_USER, password=MILVUS_PASSWORD)

@mcp.tool()
def search_kubeflow_docs(query: str, top_k: int = 5) -> str:
    _init()
    embedding = model.encode(query).tolist()
    hits = client.search(
        collection_name=COLLECTION_NAME,
        data=[embedding],
        limit=top_k,
        output_fields=["content_text", "citation_url", "file_path"],
    )[0]
    # ... format results ...

if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="0.0.0.0", port=PORT)
```
- **Key Assertions**:
  - Uses `FastMCP` library (NOT langchain or custom MCP)
  - Uses `MilvusClient` (NOT connections + Collection pattern)
  - Lazy initialization with `_init()` function using globals
  - Collection name is "kubeflow_docs_docs_rag" (DIFFERENT from server's "docs_rag")
  - Default Milvus credentials: root/Milvus
  - Transport is "streamable-http"
  - Tool decorated with `@mcp.tool()`
- **Hallucination Traps**: Collection name is "kubeflow_docs_docs_rag", NOT "docs_rag". Uses MilvusClient API (NOT pymilvus connections). Default password is "Milvus" (capital M).

---

### Q99: What is the exact KFP pipeline definition and compilation code?

- **Category**: Code Reference
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/kubeflow-pipeline.py` (lines 399-450)
- **Ground Truth Answer**:
```python
@dsl.pipeline(
    name="github-rag",
    description="RAG pipeline for processing GitHub documentation"
)
def github_rag_pipeline(
    repo_owner: str = "kubeflow",
    repo_name: str = "website", 
    directory_path: str = "content/en",
    github_token: str = "",
    base_url: str = "https://www.kubeflow.org/docs",
    chunk_size: int = 1000,
    chunk_overlap: int = 100,
    milvus_host: str = "milvus-standalone-final.docs-agent.svc.cluster.local",
    milvus_port: str = "19530",
    collection_name: str = "docs_rag"
):
    download_task = download_github_directory(...)
    chunk_task = chunk_and_embed(github_data=download_task.outputs["github_data"], ...)
    store_task = store_milvus(embedded_data=chunk_task.outputs["embedded_data"], ...)

if __name__ == "__main__":
    os.environ['KFP_DISABLE_EXECUTION_CACHING_BY_DEFAULT'] = 'true'
    kfp.compiler.Compiler().compile(
        pipeline_func=github_rag_pipeline,
        package_path="github_rag_pipeline.yaml"
    )
```
- **Key Assertions**:
  - Pipeline name: "github-rag"
  - 10 parameters with defaults
  - Three tasks chained via outputs
  - Caching disabled via env var before compilation
  - Compiled to "github_rag_pipeline.yaml"
  - Tasks connected via `outputs["github_data"]` and `outputs["embedded_data"]`
- **Hallucination Traps**: Pipeline name is "github-rag" (NOT "docs-rag"). Caching is disabled via ENV VAR, NOT a parameter.

---

### Q100: What is the exact incremental pipeline definition and how does it enforce task ordering?

- **Category**: Code Reference
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/incremental-pipeline.py` (lines 342-401)
- **Ground Truth Answer**:
```python
@dsl.pipeline(
    name="github-rag-incremental-build",
    description="Incremental RAG pipeline for processing only changed GitHub files"
)
def github_rag_incremental_pipeline(
    repo_owner: str = "kubeflow",
    repo_name: str = "website",
    changed_files: str = '[]',
    github_token: str = "",
    base_url: str = "https://www.kubeflow.org/docs",
    chunk_size: int = 1200,
    chunk_overlap: int = 100,
    milvus_host: str = "milvus-standalone-final.docs-agent.svc.cluster.local",
    milvus_port: str = "19530",
    collection_name: str = "docs_rag"
):
    delete_task = delete_old_vectors(file_paths=changed_files, ...)
    download_task = download_specific_files(file_paths=changed_files, ...)
    chunk_task = chunk_and_embed_incremental(github_data=download_task.outputs["github_data"], ...)
    store_task = store_milvus_incremental(embedded_data=chunk_task.outputs["embedded_data"], ...)
    store_task.after(delete_task)  # Explicit ordering
```
- **Key Assertions**:
  - Pipeline name: "github-rag-incremental-build"
  - `changed_files` parameter is JSON string (default '[]')
  - chunk_size is 1200 (NOT 1000 like full pipeline)
  - Uses `store_task.after(delete_task)` for explicit ordering
  - Delete and download run in PARALLEL (no dependency between them)
  - Store runs AFTER both delete and chunk (delete via `.after()`, chunk via data dependency)
- **Hallucination Traps**: Delete and download are NOT sequential — they can run in parallel. Only store is explicitly ordered after delete via `.after()`.

---

### Q101: What are the exact Python dependencies for each component?

- **Category**: Code Reference
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/requirements.txt`, `server-https/requirements.txt`, `pipelines/requirements.txt`, `kagent-feast-mcp/mcp-server/requirements.txt`
- **Ground Truth Answer**:
**WebSocket Server** (`server/requirements.txt`):
```
websockets, httpx, pymilvus, sentence-transformers, torch (CPU-only via --extra-index-url), numpy
```
**HTTPS API** (`server-https/requirements.txt`):
```
fastapi, uvicorn[standard], pydantic, httpx, sentence-transformers, pymilvus, torch (CPU-only), numpy
```
**Pipelines** (`pipelines/requirements.txt`):
```
kfp, requests, beautifulsoup4, sentence-transformers, langchain-text-splitters, torch, feast[milvus], pandas, numpy
```
**MCP Server** (`kagent-feast-mcp/mcp-server/requirements.txt`):
```
fastmcp, pymilvus, sentence-transformers, torch
```
- **Key Assertions**:
  - WS uses `websockets`, HTTPS uses `fastapi+uvicorn`
  - Both servers install torch with CPU-only extra index URL
  - Pipelines include `feast[milvus]` and `pandas`
  - Pipelines use `langchain-text-splitters` (NOT full langchain)
  - MCP server uses `fastmcp` (NOT langchain)
  - MCP server does NOT include numpy
- **Hallucination Traps**: Pipelines requirements file says `langchain-text-splitters`, NOT `langchain` (though pipeline code imports from `langchain`). Servers use CPU-only torch.

---

### Q102: What is the exact Milvus collection schema creation code?

- **Category**: Code Reference
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/kubeflow-pipeline.py` (lines 341-358)
- **Ground Truth Answer**:
```python
from pymilvus import connections, utility, FieldSchema, CollectionSchema, DataType, Collection

fields = [
    FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
    FieldSchema(name="file_unique_id", dtype=DataType.VARCHAR, max_length=512),
    FieldSchema(name="repo_name", dtype=DataType.VARCHAR, max_length=256),
    FieldSchema(name="file_path", dtype=DataType.VARCHAR, max_length=512),
    FieldSchema(name="file_name", dtype=DataType.VARCHAR, max_length=256),
    FieldSchema(name="citation_url", dtype=DataType.VARCHAR, max_length=1024),
    FieldSchema(name="chunk_index", dtype=DataType.INT64),
    FieldSchema(name="content_text", dtype=DataType.VARCHAR, max_length=2000),
    FieldSchema(name="vector", dtype=DataType.FLOAT_VECTOR, dim=768),
    FieldSchema(name="last_updated", dtype=DataType.INT64)
]
schema = CollectionSchema(fields, "RAG collection for documentation")
collection = Collection(collection_name, schema)
```
- **Key Assertions**:
  - 10 fields total
  - Primary key: auto_id INT64
  - Vector dimension: 768 (for all-mpnet-base-v2)
  - Schema description: "RAG collection for documentation"
  - VARCHAR max_lengths: file_unique_id=512, repo=256, path=512, name=256, url=1024, content=2000
  - Two INT64 fields: chunk_index and last_updated
- **Hallucination Traps**: Vector dim is 768, NOT 384 or 1536. Primary key uses auto_id, NOT manual ID. content_text max is 2000.

---

### Q103: How is the kagent Agent CRD configured? Provide the exact YAML.

- **Category**: Code Reference
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `kagent-feast-mcp/manifests/kagent/setup.yaml` (lines 38-85)
- **Ground Truth Answer**:
```yaml
apiVersion: kagent.dev/v1alpha2
kind: Agent
metadata:
  name: kubeflow-docs-agent
  namespace: <YOUR_NAMESPACE>
spec:
  description: "Kubeflow documentation assistant"
  type: Declarative
  declarative:
    modelConfig: groq-llama
    tools:
      - type: McpServer
        mcpServer:
          name: kubeflow-docs-mcp
          kind: RemoteMCPServer
          toolNames:
            - search_kubeflow_docs
    systemMessage: |-
      You are the Kubeflow Docs Assistant.
      ...
```
- **Key Assertions**:
  - API version: `kagent.dev/v1alpha2`
  - Agent type: "Declarative"
  - References modelConfig named "groq-llama"
  - Tool type is "McpServer" with kind "RemoteMCPServer"
  - Explicit toolNames list with only "search_kubeflow_docs"
  - Same system prompt as the standalone servers
- **Hallucination Traps**: API group is `kagent.dev`, NOT `kubeflow.org`. Agent type is "Declarative", NOT "Reactive". Only ONE tool registered.

---

### Q104: What are the four Kubernetes CRDs in the kagent setup.yaml? List each with its exact configuration.

- **Category**: Code Reference
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `kagent-feast-mcp/manifests/kagent/setup.yaml`
- **Ground Truth Answer**: Four resources in order:
1. **Secret** (v1): name=`kagent-groq`, type=Opaque, stores GROQ_API_KEY in stringData
2. **ModelConfig** (kagent.dev/v1alpha2): name=`groq-llama`, references Secret `kagent-groq` key `GROQ_API_KEY`, provider=`OpenAI`, baseUrl=`https://api.groq.com/openai/v1`
3. **RemoteMCPServer** (kagent.dev/v1alpha2): name=`kubeflow-docs-mcp`, url=`http://mcp-kubeflow-docs.<NAMESPACE>.svc.cluster.local:8000/mcp`
4. **Agent** (kagent.dev/v1alpha2): name=`kubeflow-docs-agent`, type=Declarative, references modelConfig `groq-llama` and RemoteMCPServer `kubeflow-docs-mcp`
- **Key Assertions**:
  - Four resources: Secret, ModelConfig, RemoteMCPServer, Agent
  - All kagent resources use v1alpha2 API
  - Groq is configured as OpenAI provider (compatible API)
  - MCP endpoint path is `/mcp` (NOT root `/`)
  - Secret uses `stringData` (NOT `data` with base64)
- **Hallucination Traps**: Groq is set as provider "OpenAI" (NOT "Groq"). MCP URL ends with `/mcp`, NOT just port. Secret uses stringData (plaintext), NOT base64.

---

### Q105: How does the MCP server Dockerfile pre-download the embedding model?

- **Category**: Code Reference
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `kagent-feast-mcp/mcp-server/Dockerfile`
- **Ground Truth Answer**:
```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY mcp-server/requirements.txt .
RUN pip install -r requirements.txt

# Pre-download the embedding model so it's baked into the image
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-mpnet-base-v2')"

COPY mcp-server/server.py .
ENV PORT=8000
EXPOSE 8000
CMD ["python", "server.py"]
```
- **Key Assertions**:
  - Uses `python:3.10-slim` (NOT 3.9 or 3.11)
  - Pre-downloads model during build via `RUN python -c`
  - Model baked into image (NOT downloaded at runtime)
  - COPY path is `mcp-server/requirements.txt` (relative to context)
  - Runs `server.py` directly (NOT via uvicorn or gunicorn)
- **Hallucination Traps**: Uses Python 3.10 (different from servers which use 3.11). Model is PRE-DOWNLOADED at build time. Does NOT run as non-root user (unlike the other server Dockerfiles).
