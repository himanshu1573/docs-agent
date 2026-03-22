# Category 1: System Architecture & Design

---

### Q1: What is the high-level architecture of the Kubeflow Docs Agent?

- **Category**: Architecture
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `README.md`
- **Ground Truth Answer**: The Kubeflow Docs Agent is a RAG-powered documentation assistant with four main components: (1) A conversational frontend UI, (2) An API server layer (WebSocket and HTTPS), (3) Kubeflow Pipelines for ETL/data ingestion, and (4) Milvus vector database for similarity search. The LLM inference is handled by KServe with vLLM backend using the Llama 3.1-8B model.
- **Key Assertions**:
  - Must mention RAG (Retrieval-Augmented Generation)
  - Must mention Milvus as the vector database
  - Must mention KServe for LLM inference
  - Must mention Kubeflow Pipelines for ETL
  - Must mention both WebSocket and HTTPS API options
- **Hallucination Traps**: The system does NOT use OpenAI API directly; it uses a self-hosted Llama model via KServe. It does NOT use Pinecone or Weaviate for vector storage.

---

### Q2: What LLM model does the Docs Agent use and how is it served?

- **Category**: Architecture
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `README.md`, `manifests/inference-service.yaml`
- **Ground Truth Answer**: The Docs Agent uses the `RedHatAI/Llama-3.1-8B-Instruct` model. It is served through KServe using the vLLM backend (`--backend=vllm`). The model is configured with a max model length of 32768 tokens and GPU memory utilization of 90%. The HuggingFace token is loaded from a Kubernetes secret named `huggingface-secret`.
- **Key Assertions**:
  - Model is `RedHatAI/Llama-3.1-8B-Instruct` (NOT vanilla Llama-3.1-8B)
  - Backend is vLLM (NOT standard HuggingFace inference)
  - Max model length is 32768
  - GPU memory utilization is 0.90 (90%)
  - Tool calling is enabled via `--enable-auto-tool-choice` and `--tool-call-parser=llama3_json`
- **Hallucination Traps**: The model is NOT GPT-4, NOT Claude, NOT Gemini. It is NOT served via Ollama or TGI.

---

### Q3: What embedding model is used for semantic search?

- **Category**: Architecture
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py`, `pipelines/kubeflow-pipeline.py`
- **Ground Truth Answer**: The system uses `sentence-transformers/all-mpnet-base-v2` for generating embeddings. This model produces 768-dimensional vectors. The same embedding model is used in both the ETL pipeline (for indexing) and the API server (for query embedding at search time).
- **Key Assertions**:
  - Model is `sentence-transformers/all-mpnet-base-v2`
  - Vector dimension is 768
  - Same model used for both indexing and querying
- **Hallucination Traps**: NOT `text-embedding-ada-002` (OpenAI), NOT `all-MiniLM-L6-v2` (different model). The dimension is NOT 384 or 1536.

---

### Q4: What are the three architectural blueprints proposed in the GSoC 2026 direction document?

- **Category**: Architecture
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: The three architectural blueprints are: (A) Self-hosted Custom Agent served via KServe — a monolithic FastAPI + LangChain/LlamaIndex container exposed as a KServe InferenceService, (B) Managed Agent via Kagent (PRIMARY LIVE TARGET) — agents declared as Kubernetes CRDs with GitOps lifecycle management, and (C) Advanced Agent Framework via LangGraph or Google ADK served through KServe — a stateful graph-based agent reasoning loop for complex multi-tool routing.
- **Key Assertions**:
  - Architecture A is self-hosted custom via KServe
  - Architecture B is Kagent-based (PRIMARY deployment target)
  - Architecture C is LangGraph or Google ADK via KServe
  - Must state Architecture B is the primary live target
- **Hallucination Traps**: There are NOT four architectures. Architecture B is the primary, NOT Architecture A.

---

### Q5: What are the four decoupled layers of the system?

- **Category**: Architecture
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: The four decoupled layers are: (1) Frontend — the user-facing conversational interface, (2) Middle Agent/Router — the orchestrator that reasons about queries and invokes tools (can include separate 'code agent' and 'docs agent'), (3) Ingestion Pipeline (KFP) — Kubeflow Pipelines for continuous ETL, chunking, and embedding, (4) Backend Vector Database — scalable ANN storage (e.g., pgvector or Milvus).
- **Key Assertions**:
  - Must list all four layers
  - Middle Agent/Router handles orchestration
  - KFP handles ingestion
  - Backend is vector database
- **Hallucination Traps**: The layers do NOT include a "caching layer" or a "monitoring layer" as core architecture layers.

---

### Q6: What are the two interaction modes designed for the system?

- **Category**: Architecture
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: The two primary interaction modes are: (1) Frontend Chat Mode (Website) — integrates with MCP for best-effort documentation responses, specialized for Official Documentation and community details, does NOT rely on the code agent, and (2) Developer IDE Mode — integrates with MCP to primarily use the code agent, is heavily repository and code-focused, understands branches for specific versions, can parse GitHub issues, and directly reads the codebase.
- **Key Assertions**:
  - Frontend Chat Mode does NOT use the code agent
  - Developer IDE Mode PRIMARILY uses the code agent
  - IDE mode understands branches for version-specific queries
  - IDE mode can parse GitHub issues
- **Hallucination Traps**: The Frontend Chat Mode is NOT designed for code debugging. The Developer IDE Mode is NOT just a CLI tool.

---

### Q7: What is the "Thin Context" MCP flow and its five steps?

- **Category**: Architecture
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: The "Thin Context" MCP flow describes how the system efficiently serves developer IDE integrations in five steps: (1) The Trigger — developer asks a question in their IDE, (2) The Handshake — the IDE agent recognizes need for official docs and sends query through the public OSS docs_agent MCP, (3) The Precision Retrieval — the Kubeflow-hosted Docs Agent searches vectorized docs and codebase for the exact snippet, (4) The 'Thin Context' Package — returns only two things: the Golden Snippet (~150-token block) and the Validation Link (direct URL), (5) The Synthesis and Verification — the IDE agent uses the thin context to generate code and appends source link.
- **Key Assertions**:
  - The returned package contains exactly TWO things: Golden Snippet and Validation Link
  - The Golden Snippet is approximately 150 tokens
  - The system guides the end user's local agent to pull the repository for broader context
  - This is designed to protect cloud credits and context windows
- **Hallucination Traps**: The system does NOT return full documents. It does NOT do the final code generation — the user's local IDE agent does that.

---

### Q8: What is the Milvus vector database schema used by the system?

- **Category**: Architecture
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/kubeflow-pipeline.py`
- **Ground Truth Answer**: The Milvus collection schema contains these fields: `id` (INT64, primary, auto_id), `file_unique_id` (VARCHAR, max 512), `repo_name` (VARCHAR, max 256), `file_path` (VARCHAR, max 512), `file_name` (VARCHAR, max 256), `citation_url` (VARCHAR, max 1024), `chunk_index` (INT64), `content_text` (VARCHAR, max 2000), `vector` (FLOAT_VECTOR, dim 768), and `last_updated` (INT64 timestamp). The collection uses COSINE metric with IVF_FLAT index.
- **Key Assertions**:
  - Vector dimension is 768
  - Primary key is auto-generated INT64
  - Uses COSINE similarity metric
  - Index type is IVF_FLAT
  - content_text max length is 2000 characters
  - citation_url max length is 1024 characters
- **Hallucination Traps**: The index type is NOT HNSW (it's IVF_FLAT). The metric is NOT L2/Euclidean (it's COSINE).

---

### Q9: How does the system handle chat history persistence?

- **Category**: Architecture
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `README.md`
- **Ground Truth Answer**: The system currently uses browser local storage for chat history management. This approach was chosen to: reduce server overhead (no server-side storage), improve performance (client-side handling), and ensure privacy (data stays on user's device). Future enhancements planned include: chat history summarization to prevent token overflow, optional server-side persistent storage, and multi-session support.
- **Key Assertions**:
  - Uses browser local storage (NOT server-side)
  - Three reasons: reduced overhead, performance, privacy
  - Future plans include summarization to prevent token overflow
- **Hallucination Traps**: The system does NOT use Redis for chat history. It does NOT use a database for session management currently.

---

### Q10: What is the search similarity metric and search parameters used?

- **Category**: Architecture
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py`
- **Ground Truth Answer**: The system uses COSINE similarity metric with `nprobe` parameter set to 32. The search returns the top 5 results by default (configurable via `top_k` parameter, minimum 1, maximum 10). The similarity score is calculated as `1 - distance` for COSINE metric in Milvus. Content text in results is truncated to 400 characters.
- **Key Assertions**:
  - Metric type is COSINE
  - nprobe is 32
  - Default top_k is 5
  - Similarity = 1 - distance
  - Content truncated to 400 characters in search results
- **Hallucination Traps**: nprobe is NOT 10 or 16. Content is NOT truncated to 200 or 500 chars.

---

### Q11: What are the three phases of the GSoC contributor work breakdown?

- **Category**: Architecture
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: Phase 1 (Ingestion & Foundation) focuses on data pipeline and vector persistence — creating KFP pipelines to crawl/chunk/embed docs, implementing code ingestion starting with kubeflow/manifests, and standing up the Vector Database. Phase 2 (Core Agent & Routing) focuses on building the semantic router/intent detection layer, implementing MCP tool integration, and writing KServe/Kagent manifests. Phase 3 (Deployment, Security & UX) focuses on hardening with Terraform/Helm, integrating guardrails/tracing, and building the frontend with feedback loop for golden dataset construction.
- **Key Assertions**:
  - Phase 1: Ingestion & Foundation
  - Phase 2: Core Agent & Routing
  - Phase 3: Deployment, Security & UX
  - Code ingestion starts with kubeflow/manifests repo
  - Phase 3 includes feedback loop for golden dataset
- **Hallucination Traps**: There are NOT four phases. Phase 1 does NOT include frontend work.

---

### Q12: What container images and versions are used in the Milvus standalone deployment?

- **Category**: Architecture
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `manifests/milvus-deployment.yaml`
- **Ground Truth Answer**: The Milvus standalone deployment uses three sidecar containers in a single pod: (1) `milvusdb/milvus:v2.3.4` — the main Milvus vector database on ports 19530 (gRPC) and 9091 (health), (2) `quay.io/coreos/etcd:v3.5.0` — metadata storage on port 2379, and (3) `minio/minio:RELEASE.2023-03-20T20-16-18Z` — object storage on port 9000. The pod has `sidecar.istio.io/inject: "false"` annotation to disable Istio sidecar injection.
- **Key Assertions**:
  - Milvus version is v2.3.4
  - etcd version is v3.5.0
  - Three containers in one pod (sidecar pattern)
  - Istio sidecar injection is DISABLED
  - Milvus port is 19530 and 9091
  - MinIO credentials are minioadmin/minioadmin
- **Hallucination Traps**: This is NOT a Helm-based deployment (it's a raw Pod manifest). Milvus does NOT run in cluster mode.

---

### Q13: What is the resource allocation for the LLM inference service?

- **Category**: Architecture
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `manifests/inference-service.yaml`, `manifests/serving-runtime.yaml`
- **Ground Truth Answer**: The KServe InferenceService requests 4 CPUs, 16Gi memory, and 1 NVIDIA GPU. The limits are set to 6 CPUs, 24Gi memory, and 1 NVIDIA GPU. These same resource specifications are defined in both the ServingRuntime and the InferenceService. The GPU is specified as `nvidia.com/gpu` and CUDA_VISIBLE_DEVICES is set to "0".
- **Key Assertions**:
  - CPU requests: 4, limits: 6
  - Memory requests: 16Gi, limits: 24Gi
  - GPU: 1 NVIDIA GPU
  - CUDA_VISIBLE_DEVICES = "0"
- **Hallucination Traps**: Does NOT use 2 GPUs. Memory limit is NOT 32Gi.

---

### Q14: What is the difference between the WebSocket proxy and HTTPS API resource allocations?

- **Category**: Architecture
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/deployment.yaml`, `server-https/deployment.yaml`
- **Ground Truth Answer**: The WebSocket proxy (ws-proxy) requests more resources: CPU 300m/1500m, Memory 1Gi/2Gi, Ephemeral Storage 4Gi/8Gi, and includes volume mounts for HuggingFace model cache (5Gi emptyDir). The HTTPS API requests fewer resources: CPU 200m/1000m, Memory 512Mi/1Gi, Ephemeral Storage 2Gi/4Gi, and does NOT include volume mounts for model cache. Both deployments run as non-root user (UID 1000) with `allowPrivilegeEscalation: false` and drop ALL capabilities.
- **Key Assertions**:
  - WS-proxy has higher resource requests than HTTPS API
  - WS-proxy has HF cache volume mount, HTTPS API does not
  - Both run as UID 1000 non-root
  - Both drop ALL capabilities
  - Both use RollingUpdate strategy with maxUnavailable=0
- **Hallucination Traps**: They do NOT have the same resource allocations. The HTTPS API does NOT have a volume mount for cache.

---

### Q15: How does the WebSocket service handle session affinity for persistent connections?

- **Category**: Architecture
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/service.yaml`
- **Ground Truth Answer**: The WebSocket service (`ws-proxy`) uses `sessionAffinity: ClientIP` with a timeout of 3600 seconds (1 hour). It exposes two ports: port 80 (targeting containerPort 8000) for HTTP, and port 8000 (targeting containerPort 8000) for WebSocket connections. The service type is ClusterIP. Prometheus scraping is disabled via annotation.
- **Key Assertions**:
  - Session affinity is ClientIP
  - Timeout is 3600 seconds (1 hour)
  - Two ports exposed: 80 and 8000
  - Service type is ClusterIP
- **Hallucination Traps**: The service type is NOT NodePort or LoadBalancer. The timeout is NOT 1800 seconds.
