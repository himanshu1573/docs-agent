# Kubeflow Docs-Agent: Complete Validation Benchmark Dataset

*Generated on: Tue Mar 17 20:13:40 IST 2026*

---

# Kubeflow Docs-Agent Validation Benchmark Dataset

## Purpose
This dataset serves as a **Gold Standard Benchmark** for evaluating the accuracy and quality of the Kubeflow Documentation AI Assistant's RAG (Retrieval-Augmented Generation) responses. It contains **150 Q&A pairs** organized across 10 categories, verified against the actual source code.

## Structure

| File | Category | Questions | Focus |
|------|----------|-----------|-------|
| `01_architecture.md` | System Architecture & Design | Q1–Q15 | High-level design, schemas, blueprints |
| `02_rag_pipeline.md` | RAG Pipeline & ETL | Q16–Q30 | Pipeline components, text cleaning, chunking |
| `03_api_server.md` | API Server & Networking | Q31–Q45 | WebSocket, HTTPS, tool calling, CORS |
| `04_kubernetes_infra.md` | Kubernetes Infrastructure | Q46–Q60 | Helm, kagent, Istio, KServe |
| `05_security_agentic.md` | Security, Agentic RAG & MCP | Q61–Q75 | OWASP, guardrails, MCP, feedback loops |
| `06_edge_cases.md` | Edge Cases & Hallucination Traps | Q76–Q90 | Trick questions, common LLM errors |
| `07_code_references.md` | Code References & Initialization | Q91–Q105 | Exact code snippets, imports, init patterns |
| `08_setup_howto.md` | Setup, Configuration & Deployment | Q106–Q120 | Step-by-step guides, Docker, client code |
| `09_advanced_code.md` | Incremental Pipeline & Advanced Code | Q121–Q135 | Task ordering, state machines, data formats |
| `10_cross_component.md` | Cross-Component Integration | Q136–Q150 | Multi-file reasoning, system analysis |

**Total: 150 Q&A pairs across 10 files**

## Q&A Schema
Each question follows this structure:

```
### Q[ID]: [Question Text]
- **Category**: [category tag]
- **Difficulty**: Easy | Medium | Hard
- **Requires Tool Call**: Yes | No
- **Source File(s)**: [file path(s) containing ground truth]
- **Ground Truth Answer**: [The correct, verified answer]
- **Key Assertions**: [Specific facts the LLM response MUST contain]
- **Hallucination Traps**: [Common wrong answers to watch for]
```

## Question Distribution

| Difficulty | Count |
|-----------|-------|
| Easy | ~40 |
| Medium | ~65 |
| Hard | ~45 |

## How to Use for Benchmarking

### Step 1: Run Queries
Feed each question to the RAG system (via WebSocket, HTTPS, or MCP).

### Step 2: Evaluate Responses
For each response, check:
- ✅ **Key Assertions**: Does the response contain each required fact?
- ❌ **Hallucination Traps**: Does the response contain any known false statements?
- 📝 **Completeness**: Does it cover the ground truth answer?

### Step 3: Score
```
Per-question score = correct_assertions / total_assertions × 100
Overall score = sum(per_question_scores) / total_questions
```

### Step 4: Report
Generate a report categorizing:
- **Accurate**: Matched all key assertions
- **Partial**: Matched some key assertions
- **Hallucinated**: Triggered hallucination traps
- **Missing**: Failed to answer

## Scoring Rubric

| Score | Rating | Action |
|-------|--------|--------|
| 90-100% | 🟢 Excellent | Production ready |
| 70-89% | 🟡 Good | Minor improvements needed |
| 50-69% | 🟠 Fair | Significant gaps in knowledge |
| < 50% | 🔴 Poor | Major rework needed |

## Categories Explained

### Architecture (Q1-Q15)
Tests understanding of the overall system design, component relationships, and technical decisions.

### RAG Pipeline (Q16-Q30)
Tests knowledge of the ETL process, text processing, embedding generation, and vector storage.

### API Server (Q31-Q45)
Tests understanding of both WebSocket and HTTPS server implementations, tool calling, and message formats.

### Kubernetes Infrastructure (Q46-Q60)
Tests deployment knowledge, Helm, kagent, Istio, KServe, and operational procedures.

### Security & Agentic RAG (Q61-Q75)
Tests understanding of security measures, MCP protocol, feedback loops, and enterprise features.

### Edge Cases (Q76-Q90)
Intentionally tricky questions designed to catch hallucinations and fabricated information.

### Code References (Q91-Q105)
Questions requiring knowledge of exact code, imports, initialization patterns, and function signatures.

### Setup How-Tos (Q106-Q120)
Step-by-step deployment guides, Docker builds, client integration code, and configuration.

### Advanced Code (Q121-Q135)
Deep dives into incremental pipeline, state machines, error handling, and data flow patterns.

### Cross-Component (Q136-Q150)
Requires reasoning across multiple files to understand system-wide interactions and inconsistencies.

## Source Files Referenced

| Source File | Questions Referencing |
|------------|----------------------|
| `server/app.py` | Q2, Q3, Q10, Q32-Q34, Q38-Q40, Q43, Q45, Q91-Q92, Q95-Q96, Q125-Q126, Q131 |
| `server-https/app.py` | Q35-Q37, Q93-Q94, Q127 |
| `pipelines/kubeflow-pipeline.py` | Q8, Q16-Q17, Q19-Q22, Q24-Q25, Q27-Q30, Q99, Q102, Q124, Q129, Q134-Q135 |
| `pipelines/incremental-pipeline.py` | Q97, Q100, Q121-Q122, Q128 |
| `gsoc2026_agentic_rag.md` | Q4-Q7, Q11, Q61-Q75 |
| `manifests/inference-service.yaml` | Q2, Q13, Q56, Q85, Q90 |
| `kagent-feast-mcp/mcp-server/server.py` | Q98, Q105, Q123, Q130 |
| `kagent-feast-mcp/manifests/kagent/setup.yaml` | Q103-Q104, Q118 |
| `kagent-feast-mcp/README.md` | Q47-Q49, Q53, Q57-Q59 |
| Dockerfiles | Q44, Q88, Q105, Q107 |
| Deployment YAMLs | Q14-Q15, Q42, Q50, Q54, Q138 |


---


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


---


# Category 2: RAG Pipeline & ETL

---

### Q16: What are the three main pipeline components in the full RAG pipeline?

- **Category**: RAG Pipeline
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/kubeflow-pipeline.py`, `pipelines/README.md`
- **Ground Truth Answer**: The three main components are: (1) `download_github_directory` — recursively fetches all `.md` and `.html` files from a specified GitHub directory using the GitHub API, (2) `chunk_and_embed` — splits content into chunks using RecursiveCharacterTextSplitter and generates embeddings using sentence-transformers on GPU, and (3) `store_milvus` — creates/recreates a Milvus collection with the proper schema and inserts vectors in batches of 1000.
- **Key Assertions**:
  - Three components: download, chunk_and_embed, store
  - Downloads `.md` and `.html` files only
  - Uses RecursiveCharacterTextSplitter
  - Batch size for Milvus insertion is 1000
- **Hallucination Traps**: Does NOT download `.py` or `.yaml` files. Does NOT use LangChain's CharacterTextSplitter (uses RecursiveCharacterTextSplitter).

---

### Q17: What text cleaning operations are performed during chunking?

- **Category**: RAG Pipeline
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/kubeflow-pipeline.py`
- **Ground Truth Answer**: The pipeline performs aggressive cleaning: (1) Removes Hugo frontmatter (both `---` and `+++` styles), (2) Removes Hugo template syntax `{{...}}`, (3) Removes HTML comments `<!--...-->` and HTML tags, (4) Removes navigation/menu artifacts (Get Started, Contribute, GenAI, Home, Menu, Navigation), (5) Cleans URLs by removing `https://...` patterns, (6) Converts markdown links `[text](url)` to just the text, (7) Normalizes whitespace (multiple spaces to single, multiple newlines to double). Files with less than 50 characters after cleaning are skipped.
- **Key Assertions**:
  - Removes Hugo frontmatter (both --- and +++ styles)
  - Removes Hugo template syntax
  - Removes HTML comments and tags
  - Removes navigation artifacts
  - Strips URLs entirely
  - Converts markdown links to plain text
  - Minimum 50 characters after cleaning to process
- **Hallucination Traps**: Does NOT remove code blocks. Does NOT remove headings. The minimum is 50 chars, NOT 100.

---

### Q18: What is the difference between the full pipeline and the incremental pipeline?

- **Category**: RAG Pipeline
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/README.md`
- **Ground Truth Answer**: The full pipeline processes the entire documentation corpus (500-1000 files, 15-30 minutes, drops and recreates the Milvus collection). The incremental pipeline processes only changed files (1-10 files, 1-3 minutes, deletes old vectors for changed files then inserts new ones). The full pipeline is for initial setup and major restructuring. The incremental pipeline is for regular updates and CI/CD integration. The full pipeline uses chunk_size=1000, while incremental uses chunk_size=1200.
- **Key Assertions**:
  - Full pipeline: DROP + Recreate collection
  - Incremental: Delete + Insert (preserves existing data)
  - Full: 500-1000 files, 15-30 minutes
  - Incremental: 1-10 files, 1-3 minutes
  - Different chunk sizes: full=1000, incremental=1200
- **Hallucination Traps**: The incremental pipeline does NOT rebuild the entire collection. The chunk sizes are DIFFERENT between the two pipelines.

---

### Q19: How does the pipeline generate citation URLs?

- **Category**: RAG Pipeline
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/kubeflow-pipeline.py`
- **Ground Truth Answer**: The pipeline constructs citation URLs by checking if the file path contains `content/en/docs`. If it does, it extracts the path after `docs/`, removes the file extension, and prepends the base_url (default: `https://www.kubeflow.org/docs`). For example, `content/en/docs/started/getting-started.md` becomes `https://www.kubeflow.org/docs/started/getting-started`. If the path doesn't match that pattern, it simply appends the full file path to the base_url. The citation_url is capped at 1024 characters.
- **Key Assertions**:
  - Special handling for paths containing `content/en/docs`
  - File extension is removed from the URL
  - Base URL is `https://www.kubeflow.org/docs`
  - Citation URL max length is 1024 characters
- **Hallucination Traps**: The URL does NOT include `.md` extension. It does NOT use a slug generation library.

---

### Q20: What base Docker images are used for each pipeline component?

- **Category**: RAG Pipeline
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/kubeflow-pipeline.py`
- **Ground Truth Answer**: Three different base images: (1) `download_github_directory` uses `python:3.9` with packages `requests` and `beautifulsoup4`, (2) `chunk_and_embed` uses `pytorch/pytorch:2.3.0-cuda12.1-cudnn8-runtime` with packages `sentence-transformers` and `langchain`, (3) `store_milvus` uses `python:3.9` with packages `pymilvus` and `numpy`. The chunk_and_embed component uses a GPU-enabled PyTorch image to accelerate embedding generation.
- **Key Assertions**:
  - Download uses python:3.9
  - Chunk_and_embed uses pytorch with CUDA 12.1 support
  - Store uses python:3.9
  - Only chunk_and_embed requires GPU
- **Hallucination Traps**: The download component does NOT use a GPU image. The PyTorch version is 2.3.0, NOT 2.0.0.

---

### Q21: How does the pipeline handle GitHub issues in addition to documentation?

- **Category**: RAG Pipeline
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/kubeflow-pipeline.py`
- **Ground Truth Answer**: The pipeline includes a `download_github_issues` component that fetches GitHub issues and comments from multiple repos for RAG indexing. It accepts comma-separated repo list, label filters, state filter (open/closed/all), and max issues per repo. It handles rate limiting with exponential backoff (max 5-minute wait), fetches all comments for each issue, filters out pull requests, and builds rich content including issue metadata (title, repo, number, URL, labels, state, dates) and comment threads with author attribution and dates.
- **Key Assertions**:
  - Supports multiple repos (comma-separated)
  - Filters out pull requests
  - Handles GitHub API rate limiting with exponential backoff
  - Maximum wait time for rate limiting is 300 seconds (5 minutes)
  - Fetches and appends all comments with author and date
  - Includes issue metadata: title, repo, number, URL, labels, state, dates
- **Hallucination Traps**: It does NOT fetch PRs (explicitly filters them out). The rate limit handling uses exponential backoff, NOT fixed intervals.

---

### Q22: What text splitting strategy and parameters are used for chunking?

- **Category**: RAG Pipeline
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/kubeflow-pipeline.py`
- **Ground Truth Answer**: The pipeline uses LangChain's `RecursiveCharacterTextSplitter` with configurable `chunk_size` (default 1000) and `chunk_overlap` (default 100). The separators are ordered by priority: `["\n\n", "\n", ". ", " ", ""]`. Content text per chunk is capped at 2000 characters when stored. The file_unique_id follows the format `{repo_name}:{file_path}`.
- **Key Assertions**:
  - Uses RecursiveCharacterTextSplitter from LangChain
  - Default chunk_size is 1000
  - Default chunk_overlap is 100
  - Separators: ["\n\n", "\n", ". ", " ", ""]
  - Content capped at 2000 chars per chunk
- **Hallucination Traps**: Does NOT use TokenTextSplitter. The overlap is 100, NOT 200. Content cap is 2000, NOT 1000.

---

### Q23: What RBAC configuration is needed for Kubeflow Pipelines to access Milvus?

- **Category**: RAG Pipeline
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `README.md`
- **Ground Truth Answer**: A Kubernetes role `milvus-access` must be created in the `docs-agent` namespace with verbs `get,list,watch` on resources `services,endpoints`. This role must be bound to the `default-editor` service account in the `kubeflow` namespace via a RoleBinding named `kfp-to-milvus-editor`. Without these permissions, RBAC errors occur during the embedding phase of the pipeline.
- **Key Assertions**:
  - Role: milvus-access in docs-agent namespace
  - Verbs: get, list, watch (read-only)
  - Resources: services, endpoints
  - ServiceAccount: kubeflow:default-editor
  - Errors occur during embedding phase without this
- **Hallucination Traps**: Does NOT require write access. The service account is NOT `default` — it's `default-editor`.

---

### Q24: How does the store_milvus component handle collection recreation?

- **Category**: RAG Pipeline
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/kubeflow-pipeline.py`
- **Ground Truth Answer**: The `store_milvus` component first checks if the collection exists using `utility.has_collection()`. If it exists, it DROPS the entire collection using `utility.drop_collection()` to fix schema mismatches. Then it creates a new collection with the correct 768-dimension schema. After insertion, it creates an IVF_FLAT index with COSINE metric and `nlist` set to `min(1024, len(records))`. Finally, it calls `collection.flush()` and `collection.load()` to make the data searchable.
- **Key Assertions**:
  - Drops existing collection before recreating (NOT upsert)
  - nlist for IVF_FLAT = min(1024, number of records)
  - Calls flush() then load() after insertion
  - Batch insertion in groups of 1000
- **Hallucination Traps**: Does NOT merge or upsert — it drops and recreates. nlist is dynamically calculated, NOT hardcoded.

---

### Q25: What is the default pipeline configuration for the full RAG pipeline?

- **Category**: RAG Pipeline
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/kubeflow-pipeline.py`
- **Ground Truth Answer**: Default parameters: repo_owner="kubeflow", repo_name="website", directory_path="content/en", github_token="" (empty), base_url="https://www.kubeflow.org/docs", chunk_size=1000, chunk_overlap=100, milvus_host="milvus-standalone-final.docs-agent.svc.cluster.local", milvus_port="19530", collection_name="docs_rag". The pipeline name is "github-rag" and execution caching is disabled by default via environment variable `KFP_DISABLE_EXECUTION_CACHING_BY_DEFAULT`.
- **Key Assertions**:
  - Source repo is kubeflow/website
  - Directory is content/en
  - Milvus host uses "milvus-standalone-final" prefix
  - Collection name is "docs_rag"
  - Caching is DISABLED by default
- **Hallucination Traps**: The directory is `content/en`, NOT `content/en/docs`. Caching is DISABLED, NOT enabled.

---

### Q26: How can the incremental pipeline be integrated with Git and webhooks?

- **Category**: RAG Pipeline
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/README.md`
- **Ground Truth Answer**: Git Integration: Use `git diff --name-only` between commits to get changed files, then filter for `.md` and `.html` extensions, and pass as JSON string. Webhook Integration: Extract files from GitHub webhook `commits` payload, combining `modified` and `added` file lists, then filter for doc file extensions. Both methods produce a JSON string of file paths to pass to the `changed_files` pipeline parameter.
- **Key Assertions**:
  - Git: uses `git diff --name-only` between commits
  - Git: filters for .md and .html
  - Webhook: checks both "modified" and "added" lists
  - Webhook: deduplicates with set()
  - Output must be JSON string
- **Hallucination Traps**: Does NOT process `deleted` files in the webhook handler shown. The changed_files parameter expects a JSON string, NOT a list.

---

### Q27: What file types does the GitHub downloader support and how does it handle them?

- **Category**: RAG Pipeline
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/kubeflow-pipeline.py`
- **Ground Truth Answer**: The downloader supports `.md` (Markdown) and `.html` files. For HTML files, it uses BeautifulSoup to extract text with `get_text(separator=' ', strip=True)`. Markdown files are kept as-is (text content from base64 decode). The downloader uses recursive traversal via the GitHub API, following directories to fetch all nested files. File content is base64 decoded from the GitHub API response.
- **Key Assertions**:
  - Only .md and .html files
  - HTML parsed with BeautifulSoup
  - Recursive directory traversal
  - Content is base64 decoded from GitHub API
- **Hallucination Traps**: Does NOT support .rst, .txt, or .yaml files. Does NOT use raw file downloads — uses the GitHub Contents API.

---

### Q28: What is the compiled pipeline output format?

- **Category**: RAG Pipeline
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/kubeflow-pipeline.py`, `pipelines/README.md`
- **Ground Truth Answer**: The pipeline is compiled using `kfp.compiler.Compiler().compile()` and outputs a YAML file. The full pipeline outputs `github_rag_pipeline.yaml` and the incremental pipeline outputs `github_rag_incremental_pipeline.yaml`. These YAML files can be uploaded to the KFP dashboard to create runs. The compilation is done with `KFP_DISABLE_EXECUTION_CACHING_BY_DEFAULT` environment variable set to `'true'`.
- **Key Assertions**:
  - Output format is YAML
  - Full pipeline: github_rag_pipeline.yaml
  - Incremental: github_rag_incremental_pipeline.yaml
  - Caching disabled during compilation
- **Hallucination Traps**: Output is NOT JSON. The pipeline is NOT run directly — it's compiled then uploaded.

---

### Q29: How does the pipeline handle GPU acceleration for embeddings?

- **Category**: RAG Pipeline
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/kubeflow-pipeline.py`
- **Ground Truth Answer**: The `chunk_and_embed` component uses a PyTorch CUDA base image (`pytorch/pytorch:2.3.0-cuda12.1-cudnn8-runtime`). At runtime, it checks `torch.cuda.is_available()` and sets the device accordingly ('cuda' or 'cpu'). The SentenceTransformer model is loaded on the detected device. This enables GPU-accelerated embedding generation when GPU nodes are available, with automatic fallback to CPU.
- **Key Assertions**:
  - Uses PyTorch CUDA 12.1 with cuDNN 8 runtime
  - Auto-detects GPU availability
  - Falls back to CPU if no GPU
  - SentenceTransformer model loaded on detected device
- **Hallucination Traps**: Does NOT require GPU (falls back to CPU). The check uses `torch.cuda.is_available()`, NOT a manual config.

---

### Q30: What future improvement is proposed for the embedding pipeline?

- **Category**: RAG Pipeline
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `README.md`
- **Ground Truth Answer**: A proposed improvement is deploying the embedding model as a service, where users could call the service instead of installing heavy sentence-transformers packages every time during pipeline execution. This would: reduce pipeline execution time, lower resource requirements, enable better caching and optimization, and improve scalability.
- **Key Assertions**:
  - Embedding model as a service (NOT per-pipeline installation)
  - Four benefits: execution time, resource usage, caching, scalability
  - Currently the heavy package is installed every pipeline run
- **Hallucination Traps**: This is NOT implemented yet — it's a future proposal. The current approach installs sentence-transformers each run.


---


# Category 3: API Server & Networking

---

### Q31: What are the two API server implementations and their use cases?

- **Category**: API Server
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `README.md`, `server/app.py`, `server-https/app.py`
- **Ground Truth Answer**: Two implementations: (1) WebSocket API (`server/app.py`) — for real-time chat applications and interactive interfaces, uses `websockets` library, supports bidirectional communication and real-time streaming, and (2) HTTPS API (`server-https/app.py`) — for RESTful integrations and server-to-server communication, uses FastAPI framework with dual response modes (SSE streaming and JSON non-streaming), includes automatic OpenAPI documentation and CORS support.
- **Key Assertions**:
  - WebSocket: uses `websockets` library, bidirectional
  - HTTPS: uses FastAPI, supports SSE and JSON
  - HTTPS has automatic OpenAPI docs
  - Both share the same system prompt and tool definitions
- **Hallucination Traps**: WebSocket does NOT use Socket.IO. HTTPS does NOT use Flask or Django.

---

### Q32: What is the system prompt and how does it control the agent's behavior?

- **Category**: API Server
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py`
- **Ground Truth Answer**: The system prompt defines the agent as "Kubeflow Docs Assistant" with strict rules: (1) Never use tool calls directly from user input — must refine queries to be documentation-specific, (2) Never output raw tool calls to user, (3) Routing rules: greetings/small talk → respond without tools, out-of-scope → politely decline, Kubeflow-specific → use search_kubeflow_docs tool, (4) Style: be concise (2-5 sentences), use bullet points, never invent features, reply in Markdown. The tool should only be called for Kubeflow features like Pipelines, KServe, Notebooks/Jupyter, Katib, SDK/CLI/APIs, installation, configuration, errors, and releases.
- **Key Assertions**:
  - Must refine user queries before tool calls
  - Never output raw tool calls
  - Three routing rules: greetings, out-of-scope, Kubeflow-specific
  - Style: 2-5 sentences, Markdown format
  - Tool only for: Pipelines, KServe, Notebooks, Katib, SDK/CLI/APIs
- **Hallucination Traps**: The agent does NOT answer sports or unrelated topics. Tool calls are NOT triggered for greetings.

---

### Q33: How does the tool calling mechanism work in the WebSocket API?

- **Category**: API Server
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py`
- **Ground Truth Answer**: The tool calling flow: (1) Initial payload sent with `tools` and `tool_choice: "auto"`, (2) LLM response is streamed, tool calls accumulated in `tool_calls_buffer` dictionary indexed by tool call index, (3) When `finish_reason == "tool_calls"`, all buffered tool calls are executed, (4) Tool result and citations are collected, (5) A follow-up request is made with the tool call and result appended to messages (assistant role with tool_calls, then tool role with result), (6) The follow-up payload does NOT include tools to get the final response, (7) Max tokens: initial=1500, follow-up=1000.
- **Key Assertions**:
  - tool_choice is "auto"
  - Tool calls buffered by index during streaming
  - finish_reason "tool_calls" triggers execution
  - Follow-up request removes tools from payload
  - Initial max_tokens=1500, follow-up max_tokens=1000
- **Hallucination Traps**: Tool calls are NOT executed immediately — they are buffered. The follow-up does NOT include tools in the payload.

---

### Q34: What is the search_kubeflow_docs tool definition?

- **Category**: API Server
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py`
- **Ground Truth Answer**: The `search_kubeflow_docs` tool is a function-type tool with two parameters: (1) `query` (string, required, minLength=1) — a short focused search string, and (2) `top_k` (integer, optional, default=5, min=1, max=10) — number of hits to retrieve. It explicitly searches for Kubeflow-specific questions about Pipelines, KServe, Notebooks/Jupyter, Katib, or SDK/CLI/APIs. The tool has `additionalProperties: false` set.
- **Key Assertions**:
  - Type is "function"
  - query is required, minLength=1
  - top_k range is 1-10, default 5
  - additionalProperties is false
  - Only for Kubeflow features, setup, usage, errors, version differences
- **Hallucination Traps**: There is only ONE tool, NOT multiple tools. top_k max is 10, NOT 20.

---

### Q35: How does the HTTPS API handle streaming vs non-streaming responses?

- **Category**: API Server
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `server-https/app.py`
- **Ground Truth Answer**: The `ChatRequest` model has a `stream` parameter (optional, default True). When `stream=True`, the API returns a `StreamingResponse` with `media_type="text/event-stream"` (SSE), sending events of types: content, tool_result, citations, done, error. When `stream=False`, it internally collects all streaming chunks via `get_non_streaming_response()` and returns a JSON object with `response` (string) and `citations` (list or null). Both modes use the same underlying `stream_llm_response()` generator.
- **Key Assertions**:
  - Default is streaming (stream=True)
  - Streaming uses SSE (text/event-stream)
  - Non-streaming returns JSON with response + citations
  - Both use the same underlying generator
  - SSE event types: content, tool_result, citations, done, error
- **Hallucination Traps**: Default is streaming, NOT non-streaming. Non-streaming does NOT use a separate API endpoint.

---

### Q36: What CORS configuration is used in the HTTPS API?

- **Category**: API Server
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `server-https/app.py`
- **Ground Truth Answer**: The FastAPI app uses CORSMiddleware with `allow_origins=["*"]` (all origins), `allow_credentials=True`, `allow_methods=["*"]` (all methods), and `allow_headers=["*"]` (all headers). The streaming response also includes explicit CORS headers: `Access-Control-Allow-Origin: *` and `Access-Control-Allow-Headers: Cache-Control`. The API includes explicit OPTIONS handlers for `/chat`, `/`, and `/health` endpoints.
- **Key Assertions**:
  - allow_origins is ["*"] (all origins)
  - allow_credentials is True
  - Explicit OPTIONS handlers for three endpoints
  - Streaming has additional CORS headers
- **Hallucination Traps**: Origins are NOT restricted to specific domains. There is a note saying "In production, specify your actual domains" but the current config allows all.

---

### Q37: What are all the API endpoints in the HTTPS server?

- **Category**: API Server
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `server-https/app.py`
- **Ground Truth Answer**: The HTTPS API has these endpoints: (1) `GET /` — returns hello message with service name, (2) `GET /health` — health check returning {status: "healthy", service: "https-api"}, (3) `POST /chat` — main chat endpoint accepting message and optional stream boolean, (4) `OPTIONS /chat` — CORS preflight, (5) `OPTIONS /` — CORS preflight for root, (6) `OPTIONS /health` — CORS preflight for health. The FastAPI app title is "Kubeflow Docs API Service" version "1.0.0".
- **Key Assertions**:
  - 6 total endpoints (3 main + 3 OPTIONS)
  - Health returns "healthy" and "https-api"
  - Chat is POST only
  - App title: "Kubeflow Docs API Service" v1.0.0
- **Hallucination Traps**: There is NO `/docs` endpoint explicitly — FastAPI auto-generates it. There is NO WebSocket endpoint in the HTTPS server.

---

### Q38: How does the Milvus search function connect and disconnect?

- **Category**: API Server
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py`
- **Ground Truth Answer**: The `milvus_search` function connects using `connections.connect(alias="default", host=MILVUS_HOST, port=MILVUS_PORT)` at the start of each search. After the search, it always disconnects in a `finally` block using `connections.disconnect(alias="default")`. The disconnect is wrapped in its own try/except to prevent errors from hiding the original exception. The function loads the collection with `collection.load()` before each search.
- **Key Assertions**:
  - Connect/disconnect on every search call (NOT persistent)
  - Uses alias "default"
  - Disconnect in finally block
  - Disconnect wrapped in try/except
  - Collection loaded before each search
- **Hallucination Traps**: Does NOT use connection pooling. Does NOT maintain a persistent connection. The connection is NOT global.

---

### Q39: How does the WebSocket server handle health checks?

- **Category**: API Server
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py`
- **Ground Truth Answer**: The WebSocket server uses the `process_request` hook of the websockets library to intercept HTTP requests before WebSocket upgrade. The `health_check` function checks if the path is `/health` and returns `(200, [("Content-Type", "text/plain")], b"OK")`. For non-health paths, it returns `None` which allows the WebSocket upgrade to proceed. The server also has `ping_interval=30` and `ping_timeout=10` for WebSocket keepalive.
- **Key Assertions**:
  - Health check is an HTTP intercept, NOT a WebSocket handler
  - Returns 200 with "OK" text
  - Non-health paths return None (proceed to WebSocket)
  - ping_interval=30, ping_timeout=10
- **Hallucination Traps**: Health check does NOT use a separate HTTP server. It does NOT return JSON.

---

### Q40: How does the WebSocket server handle incoming messages?

- **Category**: API Server
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py`
- **Ground Truth Answer**: The `handle_websocket` function: (1) Sends a welcome message of type "system" with content "Connected to Kubeflow Documentation Assistant", (2) Handles both bytes and string messages (decodes bytes with UTF-8), (3) Tries to parse as JSON first — if it's a dict with "message" key, extracts the message, (4) Falls back to treating the raw string as plain text if JSON parse fails, (5) Catches `ConnectionClosedError` specifically for WebSocket disconnections. All message types are logged with first 100 characters.
- **Key Assertions**:
  - Welcome message is type "system"
  - Handles both bytes and string input
  - Tries JSON parse, falls back to plain text
  - JSON message extracted from "message" key
  - Catches ConnectionClosedError specifically
- **Hallucination Traps**: Does NOT require JSON format — plain text works. Does NOT support binary file uploads.

---

### Q41: What is the Istio VirtualService configuration for the HTTPS API?

- **Category**: API Server
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `server-https/virtualservice.yaml`
- **Ground Truth Answer**: The VirtualService `https-api-vs` in namespace `docs-agent` routes through `kubeflow/kubeflow-gateway`, matches hosts `'*'`, matches exact URI `/api/agent`, rewrites the URI to `/`, and routes to destination `https-api.docs-agent.svc.cluster.local` on port 80. The timeout is set to `0s` (no timeout/unlimited).
- **Key Assertions**:
  - Name: https-api-vs
  - Gateway: kubeflow/kubeflow-gateway
  - Match path: /api/agent (exact match)
  - Rewrite to: /
  - Destination port: 80
  - Timeout: 0s (unlimited)
- **Hallucination Traps**: Path is `/api/agent`, NOT `/api/docs`. Timeout is 0s (unlimited), NOT 30s. Destination port is 80, NOT 8000.

---

### Q42: What Kubernetes probes are configured for the API deployments?

- **Category**: API Server
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/deployment.yaml`, `server-https/deployment.yaml`
- **Ground Truth Answer**: Both deployments configure identical probe settings. Liveness probe: HTTP GET on `/health` port 8000, initialDelaySeconds=30, periodSeconds=10, timeoutSeconds=5, failureThreshold=3. Readiness probe: HTTP GET on `/health` port 8000, initialDelaySeconds=10, periodSeconds=5, timeoutSeconds=3, failureThreshold=3. The readiness probe starts earlier (10s vs 30s) and checks more frequently (5s vs 10s).
- **Key Assertions**:
  - Both use /health on port 8000
  - Liveness: 30s delay, 10s period, 5s timeout
  - Readiness: 10s delay, 5s period, 3s timeout
  - Both have failureThreshold=3
  - Readiness checks more frequently than liveness
- **Hallucination Traps**: They do NOT use TCP probes. The readiness probe starts BEFORE the liveness probe.

---

### Q43: How does the citation deduplication work across tool calls?

- **Category**: API Server
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py`
- **Ground Truth Answer**: Citations are collected throughout the conversation in a `citations_collector` list. During tool execution, `execute_tool` returns individual citations per search hit, which are extended into the collector. At the end of `handle_chat`, duplicates are removed while preserving order using a simple loop: iterating through all citations and only adding to `unique_citations` list if the citation is not already present. The deduplicated citations are sent as a single "citations" type message before the "done" signal.
- **Key Assertions**:
  - citations_collector is passed through the entire call chain
  - Deduplication preserves order
  - Uses simple list iteration (NOT set)
  - Citations sent before "done" signal
  - Individual hits checked with `if citation_url not in citations`
- **Hallucination Traps**: Does NOT use a set for deduplication (that would lose order). Citations are sent ONCE at the end, NOT per tool call.

---

### Q44: What environment variables are set in the WebSocket Dockerfile vs the HTTPS Dockerfile?

- **Category**: API Server
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/Dockerfile`, `server-https/Dockerfile`
- **Ground Truth Answer**: The WebSocket Dockerfile (server/) sets 5 environment variables: HF_HOME, TRANSFORMERS_CACHE, SENTENCE_TRANSFORMERS_HOME, XDG_CACHE_HOME (all pointing to /home/appuser/.cache/), and PORT=8000. It also creates the cache directories and sets ownership to appuser. The HTTPS Dockerfile (server-https/) only sets PORT=8000 — it does NOT create any cache directories for ML models. Both use python:3.11-slim base, create a non-root user (appuser, UID 1000), and copy only `app.py`.
- **Key Assertions**:
  - WS has 5 env vars, HTTPS has only 1 (PORT)
  - WS creates cache dirs for HuggingFace/SentenceTransformers
  - HTTPS does NOT create cache dirs
  - Both use python:3.11-slim
  - Both run as non-root UID 1000
- **Hallucination Traps**: The HTTPS Dockerfile is SIMPLER than the WS one. Both use python:3.11, NOT 3.9.

---

### Q45: What are the WebSocket message types sent by the server?

- **Category**: API Server
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py`
- **Ground Truth Answer**: The WebSocket server sends six message types: (1) `system` — welcome/connection message, (2) `content` — streaming LLM response text, (3) `tool_result` — result from tool execution (includes tool_name and content), (4) `citations` — list of unique citation URLs, (5) `error` — error messages from various failure points, (6) `done` — completion signal. All messages are JSON serialized with a `type` field.
- **Key Assertions**:
  - Six message types: system, content, tool_result, citations, error, done
  - All are JSON with "type" field
  - tool_result includes tool_name
  - citations contains a list of URLs
  - done is sent last
- **Hallucination Traps**: There is NO "typing" or "thinking" message type. The "done" signal does NOT include any content.


---


# Category 4: Kubernetes Infrastructure

---

### Q46: How do you install Milvus on Kubernetes using Helm?

- **Category**: K8s Infrastructure
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `README.md`
- **Ground Truth Answer**: Add the Helm repo with `helm repo add milvus https://milvus-io.github.io/milvus-helm/` then `helm repo update`. Install with: `helm upgrade --install my-release zilliztech/milvus -n docs-agent` with flags: `cluster.enabled=false`, `standalone.enabled=true`, `etcd.replicaCount=1`, `etcd.persistence.enabled=false`, `minio.mode=standalone`, `minio.replicas=1`, `pulsar.enabled=false`, `pulsarv3.enabled=false`, and `standalone.podAnnotations."sidecar.istio.io/inject"="false"`.
- **Key Assertions**:
  - Uses zilliztech/milvus chart (NOT milvus/milvus)
  - Standalone mode (NOT cluster mode)
  - Single etcd replica with persistence disabled
  - Pulsar and PulsarV3 both disabled
  - Istio sidecar injection disabled via pod annotation
- **Hallucination Traps**: The Helm repo is from zilliztech, NOT from milvus directly. Pulsar is disabled (NOT needed for standalone).

---

### Q47: What is the kagent deployment process?

- **Category**: K8s Infrastructure
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `kagent-feast-mcp/README.md`
- **Ground Truth Answer**: kagent is deployed in two Helm steps: (1) Install CRDs: `helm install kagent-crds oci://ghcr.io/kagent-dev/kagent/helm/kagent-crds`, (2) Install controller with many agents disabled: `helm install kagent oci://ghcr.io/kagent-dev/kagent/helm/kagent`. The install disables 8 built-in agents (argo-rollouts, cilium-debug, cilium-manager, cilium-policy, helm, istio, k8s, kgateway) and 3 tools (grafana-mcp, querydoc, observability). Then apply custom agent config with `kubectl apply -f manifests/kagent/setup.yaml`. Access via port-forward to kagent-ui on port 8080.
- **Key Assertions**:
  - Two Helm installs: CRDs then controller
  - Uses OCI registry (ghcr.io)
  - Disables 8 built-in agents
  - Disables 3 tools (grafana-mcp, querydoc, observability-agent)
  - Custom config applied separately via kubectl
  - UI on port 8080
- **Hallucination Traps**: NOT a single Helm install — requires TWO separate installs. Does NOT enable all agents.

---

### Q48: What Istio AuthorizationPolicies are needed for Milvus?

- **Category**: K8s Infrastructure
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `kagent-feast-mcp/README.md`
- **Ground Truth Answer**: Three AuthorizationPolicies are needed when Istio sidecars are present (pods showing 2/2): (1) `allow-milvus-standalone` — allows access to Milvus on ports 19530 and 9091, (2) `allow-milvus-etcd` — allows access to etcd on ports 2379 and 2380, (3) `allow-milvus-minio` — allows access to MinIO on ports 9000 and 9001. These are needed because the cluster's `global-deny-all` policy blocks traffic by default.
- **Key Assertions**:
  - Three policies for: Milvus, etcd, MinIO
  - Milvus ports: 19530 (gRPC) and 9091 (health)
  - etcd ports: 2379 and 2380
  - MinIO ports: 9000 and 9001
  - Only needed when Istio sidecars are present (2/2 pods)
- **Hallucination Traps**: NOT needed when pods show 1/1 (no sidecar). Does NOT open all ports — only specific ones.

---

### Q49: How do you troubleshoot Milvus RBAC access denied issues?

- **Category**: K8s Infrastructure
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `kagent-feast-mcp/README.md`
- **Ground Truth Answer**: Use kubectl port-forward to isolate: `kubectl port-forward deployment/milvus-standalone 19530:19530 &`. Then test connection with pymilvus to localhost:19530. If port-forward works but direct connection fails, the issue is Istio blocking traffic — fix by applying the AuthorizationPolicies from `manifests/istio/`. Kill the port-forward with `kill %1`.
- **Key Assertions**:
  - Use port-forward to bypass Istio for diagnosis
  - If port-forward works but direct fails → Istio issue
  - Fix by applying AuthorizationPolicies
  - Port 19530 for Milvus gRPC
- **Hallucination Traps**: The issue is NOT Milvus authentication — it's Istio network policy. Fix is NOT to disable Istio.

---

### Q50: What security context is applied to the API deployments?

- **Category**: K8s Infrastructure
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/deployment.yaml`, `server-https/deployment.yaml`
- **Ground Truth Answer**: Both deployments have: `allowPrivilegeEscalation: false`, `runAsNonRoot: true`, `runAsUser: 1000`, and `capabilities.drop: ["ALL"]`. The WS-proxy deployment additionally includes a volume mount for HuggingFace cache with an emptyDir volume limited to 5Gi. Both use `RollingUpdate` strategy with `maxUnavailable: 0` and `maxSurge: 1` for zero-downtime deployments.
- **Key Assertions**:
  - No privilege escalation
  - Runs as non-root user 1000
  - Drops ALL capabilities
  - Zero-downtime rolling updates
  - WS-proxy has 5Gi emptyDir volume
- **Hallucination Traps**: Does NOT run as root. Does NOT use `privileged: true`. The emptyDir is NOT a PVC.

---

### Q51: What are the debug commands for checking system status?

- **Category**: K8s Infrastructure
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `README.md`
- **Ground Truth Answer**: Four main debug commands: (1) Check Milvus: `kubectl get pods -n docs-agent | grep milvus`, (2) Check KServe: `kubectl get inferenceservice -n docs-agent`, (3) Check API logs: `kubectl logs -f deployment/docs-assistant-api`, (4) Test Milvus connection: `python -c "from pymilvus import connections; connections.connect('default', host='your-milvus-host', port='19530'); print('Connected!')"`.
- **Key Assertions**:
  - Uses kubectl get pods for Milvus
  - Uses kubectl get inferenceservice for KServe
  - Uses kubectl logs -f for streaming logs
  - Python one-liner to test Milvus
- **Hallucination Traps**: KServe uses `inferenceservice` resource type, NOT `deployment`. Milvus test uses pymilvus, NOT curl.

---

### Q52: How is Milvus external access configured?

- **Category**: K8s Infrastructure
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `README.md`
- **Ground Truth Answer**: For external access (e.g., from different clusters), expose the Milvus service using: `kubectl expose service my-release-milvus --name milvus-external --type=NodePort --port=19530`. The internal connection uses the DNS name `my-release-milvus.docs-agent.svc.cluster.local` on port 19530.
- **Key Assertions**:
  - Uses NodePort service type for external access
  - Port 19530
  - New service name: milvus-external
  - Internal DNS: my-release-milvus.docs-agent.svc.cluster.local
- **Hallucination Traps**: External access uses NodePort, NOT LoadBalancer or Ingress. The original service is NOT modified.

---

### Q53: What are the kagent cleanup steps?

- **Category**: K8s Infrastructure
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `kagent-feast-mcp/README.md`
- **Ground Truth Answer**: Cleanup in order: (1) Uninstall kagent controller: `helm uninstall kagent`, (2) Delete all CRs: `kubectl delete agent,remotemcpserver,modelconfig --all`, (3) Uninstall Milvus: `helm uninstall milvus`, (4) Delete leftover PVCs: `kubectl delete pvc -l app.kubernetes.io/instance=milvus`, (5) Delete MCP server: `kubectl delete -f manifests/mcp-server/mcp-server.yaml`, (6) Delete Istio policies: `kubectl delete -f manifests/istio/`.
- **Key Assertions**:
  - 6 cleanup steps in specific order
  - Helm uninstall for kagent and Milvus
  - Explicit PVC deletion for Milvus data
  - Deletes three CRD types: agent, remotemcpserver, modelconfig
- **Hallucination Traps**: PVCs are NOT auto-deleted with Helm uninstall. CRDs include remotemcpserver (NOT just agent).

---

### Q54: What are the deployment environment variables for the WS-proxy?

- **Category**: K8s Infrastructure
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/deployment.yaml`
- **Ground Truth Answer**: The WS-proxy deployment sets these env vars: KSERVE_URL (http://llama.docs-agent.svc.cluster.local/openai/v1/chat/completions), MODEL (llama3.1-8B), PORT (8000), PYTHONUNBUFFERED (1), HF_HOME (/home/appuser/.cache/huggingface), TRANSFORMERS_CACHE (/home/appuser/.cache/huggingface), SENTENCE_TRANSFORMERS_HOME (/home/appuser/.cache/sentence_transformers), XDG_CACHE_HOME (/home/appuser/.cache).
- **Key Assertions**:
  - 8 environment variables total
  - KSERVE_URL uses internal K8s DNS
  - PYTHONUNBUFFERED=1 for real-time logging
  - Four cache-related env vars for ML models
  - All cache paths under /home/appuser/.cache/
- **Hallucination Traps**: The KSERVE_URL includes `/openai/v1/chat/completions` path. PYTHONUNBUFFERED is set for logging, NOT performance.

---

### Q55: What is the KServe ServingRuntime configuration?

- **Category**: K8s Infrastructure
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `manifests/serving-runtime.yaml`
- **Ground Truth Answer**: The ServingRuntime named `llm-runtime` in namespace `docs-agent` uses apiVersion `serving.kserve.io/v1alpha1`. It supports the `huggingface` model format (version "1") with autoSelect=true. The container uses image `kserve/huggingfaceserver:latest-gpu` with command `["python", "-m", "huggingfaceserver"]`. Resources: requests 4 CPU, 16Gi memory, 1 GPU; limits 6 CPU, 24Gi memory, 1 GPU.
- **Key Assertions**:
  - Name: llm-runtime
  - API version: v1alpha1 (NOT v1beta1)
  - Image: kserve/huggingfaceserver:latest-gpu
  - Command runs huggingfaceserver module
  - Model format: huggingface with autoSelect
- **Hallucination Traps**: ServingRuntime API is v1alpha1, InferenceService API is v1beta1 — they are DIFFERENT. Image is NOT a vLLM image directly.

---

### Q56: How does the InferenceService enable tool calling?

- **Category**: K8s Infrastructure
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `manifests/inference-service.yaml`
- **Ground Truth Answer**: Tool calling is enabled through three vLLM arguments in the InferenceService args: `--enable-auto-tool-choice` (enables automatic tool call detection), `--tool-call-parser=llama3_json` (uses Llama 3 JSON format for parsing tool calls), and `--enable-tool-call-parser` (enables the tool call parser). Additionally, `--max-model-len=32768` sets the context window and `--gpu-memory-utilization=0.90` allocates 90% GPU memory.
- **Key Assertions**:
  - Three tool-related args
  - Parser is llama3_json
  - max-model-len is 32768
  - gpu-memory-utilization is 0.90
  - Backend is vllm
- **Hallucination Traps**: The parser is `llama3_json`, NOT `hermes` or `default`. These are vLLM args, NOT KServe native features.

---

### Q57: What placeholders need to be customized before deployment?

- **Category**: K8s Infrastructure
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `kagent-feast-mcp/README.md`
- **Ground Truth Answer**: Three main placeholders: (1) `<YOUR_NAMESPACE>` — any K8s namespace, used in manifests, setup.yaml, Istio policies, and all kubectl commands, (2) `<YOUR_DOCKERHUB_USERNAME>` — Docker Hub registry account, used for building and pushing MCP image, referenced in mcp-server.yaml, (3) `<YOUR_GROQ_API_KEY>` — Groq API key (or other OpenAI-compatible provider), used in setup.yaml under stringData.GROQ_API_KEY for the ModelConfig Secret.
- **Key Assertions**:
  - Three placeholders to fill
  - Namespace used across multiple files
  - Docker username for MCP server image
  - Groq key stored as K8s Secret
  - feast_repo/ folder is legacy/example and NOT required
- **Hallucination Traps**: The LLM key is for Groq (NOT OpenAI directly). The feast_repo is NOT required for standard setup.

---

### Q58: What is the complete MCP server deployment flow?

- **Category**: K8s Infrastructure
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `kagent-feast-mcp/README.md`
- **Ground Truth Answer**: From the mcp-server/ directory: (1) Build the Docker image: `docker build -t <USERNAME>/mcp-kubeflow-docs:latest .`, (2) Push to registry: `docker push <USERNAME>/mcp-kubeflow-docs:latest`, (3) Update the image reference in manifests/mcp-server/mcp-server.yaml, (4) Deploy with `kubectl apply -f manifests/mcp-server/mcp-server.yaml`, (5) Verify with `kubectl get pods -l app=mcp-kubeflow-docs`.
- **Key Assertions**:
  - Image name: mcp-kubeflow-docs
  - Build from mcp-server/ directory
  - Must update manifest with actual image name
  - Verify with label selector app=mcp-kubeflow-docs
- **Hallucination Traps**: Image is NOT pre-built — must build and push yourself. The manifest must be UPDATED with your username.

---

### Q59: What are the seven steps in the full kagent deployment guide?

- **Category**: K8s Infrastructure
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `kagent-feast-mcp/README.md`
- **Ground Truth Answer**: (1) Install Milvus via Helm with standalone config, (2) Apply Istio AuthorizationPolicies if sidecars present, (3) Test Milvus connection via pymilvus, (4) Run the KFP Pipeline — compile and upload to KFP dashboard, (5) Build, push, and deploy MCP Server, (6) Install kagent (CRDs + controller) via Helm with disabled built-in agents, then apply custom setup.yaml, (7) Access kagent UI via port-forward on port 8080.
- **Key Assertions**:
  - 7 distinct steps in order
  - Istio policies BEFORE KFP pipeline
  - KFP pipeline runs BEFORE MCP server deployment
  - kagent installed AFTER MCP server
  - UI accessed via port-forward
- **Hallucination Traps**: Order matters — Milvus FIRST, kagent LAST. KFP pipeline is step 4, NOT step 6.

---

### Q60: What are the prerequisites for deploying the docs-agent system?

- **Category**: K8s Infrastructure
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `README.md`, `kagent-feast-mcp/README.md`
- **Ground Truth Answer**: Prerequisites include: Kubernetes cluster (1.20+), Helm 3.x, Kubeflow Pipelines, GPU nodes (for LLM inference), SSL certificate (for HTTPS API), Python 3.9+, kubectl access, a Groq API key (or OpenAI-compatible LLM provider), and container registry access. The system is primarily deployed on Oracle Cloud Infrastructure (OCI) community cluster.
- **Key Assertions**:
  - Kubernetes 1.20+
  - Helm 3.x
  - GPU nodes required
  - SSL certificate required for HTTPS
  - Python 3.9+
  - Primary deployment on OCI
- **Hallucination Traps**: Does NOT require GKE or EKS specifically. Primary cloud is OCI (Oracle), NOT AWS or GCP.


---


# Category 5: Security, Agentic RAG & MCP

---

### Q61: What are the OWASP LLM Top 10 mitigations implemented?

- **Category**: Security
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: Three OWASP mitigations: (1) Prompt Injection & System Prompting — properly scoped secure system prompt with strict behavior boundaries, segregated system prompts, structural boundary markers for user input, and a lightweight classifier before LLM, (2) Excessive Agency — agent service account operates with least privilege, MCP tools have zero write access (strictly Read-Only), (3) Data/Model Poisoning — KFP pipelines enforce cryptographic signature checks on source repos.
- **Key Assertions**:
  - Three specific OWASP categories addressed
  - MCP tools are strictly READ-ONLY
  - Cryptographic signature checks on source repos
  - Lightweight classifier for input sanitization
  - Principle of least privilege for service accounts
- **Hallucination Traps**: Tools have ZERO write access. The classifier is lightweight, NOT a full LLM.

---

### Q62: What guardrail model is proposed for output filtering?

- **Category**: Security
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: A fast, local guardrail model (e.g., Llama-Guard or explicit heuristics) deployed natively in KServe that intercepts LLM outputs to strip toxic/violent language and ensure Kubeflow brand safety. The guardrail is deployed as a separate KServe service intercepting outputs.
- **Key Assertions**:
  - Llama-Guard or heuristics-based
  - Deployed in KServe natively
  - Intercepts OUTPUT (not input)
  - Purpose: strip toxic/violent language + brand safety
  - Fast and local (not remote API)
- **Hallucination Traps**: The guardrail filters OUTPUTS, NOT just inputs. It is NOT an external API like OpenAI moderation.

---

### Q63: How does the system handle idempotent deployments?

- **Category**: Security
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: All Helm charts and Terraform modules utilize remote state and declarative drift detection. Deployments are designed to run safely in automated git-sync modes (e.g., ArgoCD) without mutating persistent data destructively. This ensures repeated deployments produce the same result.
- **Key Assertions**:
  - Remote state for Helm/Terraform
  - Declarative drift detection
  - Safe for ArgoCD git-sync
  - Does NOT mutate persistent data destructively
- **Hallucination Traps**: NOT just about Helm — includes Terraform. ArgoCD is the example git-sync tool, NOT FluxCD.

---

### Q64: What retry logic and error handling strategy is specified?

- **Category**: Security
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: Robust retry logic with exponential backoff and jitter for Vector DB retrievals and LLM API timeouts. If tools strictly fail, the agent transparently degrades by informing the user: "Live code context is currently unreachable." The agent does NOT crash — it gracefully handles failures.
- **Key Assertions**:
  - Exponential backoff WITH jitter
  - Applies to Vector DB and LLM API calls
  - Graceful degradation (NOT crash)
  - Specific message: "Live code context is currently unreachable"
- **Hallucination Traps**: Uses jitter (NOT simple fixed backoff). Degradation message is specific text, NOT a generic error.

---

### Q65: What observability and telemetry tracing is recommended?

- **Category**: Security
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: End-to-end OpenTelemetry (OTel) distributed tracing tracking: Frontend Request → Agent Routing → Vector DB Query Latency → LLM Generation Time. This enables graphing bottleneck latency and debugging complex hallucination chains. CI/CD includes telemetry validation mocked in CI to ensure OTel spans propagate correctly.
- **Key Assertions**:
  - Uses OpenTelemetry (OTel)
  - Four-stage tracing: Frontend → Routing → VectorDB → LLM
  - Purpose: latency bottlenecks + hallucination debugging
  - OTel spans validated in CI mocks
- **Hallucination Traps**: Uses OpenTelemetry, NOT Jaeger directly. NOT Prometheus for tracing (that's for metrics).

---

### Q66: How does the feedback loop and golden dataset construction work?

- **Category**: Agentic RAG
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: The frontend UI includes a thumbs up/down feedback mechanism. All inputs and outputs are logged. A server-side webhook collects three data points: the prompt, the traced vector context retrieved, and the agent's faulty response. This data constructs a "golden dataset" used to manually fix outputs or automatically fine-tune the LLM (adjusting retrieval logic, optimizing temperatures, shifting weights). These efforts integrate with Katib for hyperparameter tuning over the RAG architecture.
- **Key Assertions**:
  - Thumbs up/down in UI
  - Webhook collects: prompt + vector context + response
  - Golden dataset for both manual fixes and auto-tuning
  - Integrates with Katib for hyperparameter tuning
  - Three optimization targets: retrieval logic, temperature, weights
- **Hallucination Traps**: Katib is used for tuning, NOT MLflow. Data is server-side collected, NOT just client-side.

---

### Q67: What continuous evaluation frameworks are recommended?

- **Category**: Agentic RAG
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: Both offline and online evaluation using frameworks like RAGAS, LangSmith, or TruLens. Metrics measured: context precision, answer recall, and factual groundedness. Purpose: ensure model drifts or bad documentation updates don't silently degrade response quality over time.
- **Key Assertions**:
  - Three framework options: RAGAS, LangSmith, TruLens
  - Both offline AND online evaluation
  - Three metrics: context precision, answer recall, factual groundedness
  - Guards against model drift and bad doc updates
- **Hallucination Traps**: NOT just offline evaluation — includes online. RAGAS is NOT the only option.

---

### Q68: What data isolation and multi-tenancy approach is proposed?

- **Category**: Security
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: Physical or logical isolation of Vector Collections. The "Documentation" collection and "Release Code" collection have separated RBAC and indexing to prevent "noisy neighbor" semantic overlap. For multi-tenant support (separate Kubeflow Sub-projects), namespace-level vector isolation prevents cross-contamination.
- **Key Assertions**:
  - Physical OR logical collection isolation
  - Separate RBAC per collection
  - Prevents noisy neighbor semantic overlap
  - Namespace-level isolation for multi-tenancy
  - Docs and Code are separate collections
- **Hallucination Traps**: NOT a single unified collection. Isolation can be physical OR logical (both options).

---

### Q69: What cost monitoring and alerting is planned?

- **Category**: Security
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: Strict cost-monitoring dashboards (integrating with Kubecost or native OCI billing metrics). Automated OCI budget alerts trigger Webhooks (e.g., PagerDuty/Slack) if daily LLM inference or vector storage costs exceed predefined thresholds. Maintainers can defensively scale down or enforce stricter rate limits.
- **Key Assertions**:
  - Kubecost or OCI billing integration
  - Automated budget alerts via webhooks
  - PagerDuty or Slack notifications
  - Two cost categories: LLM inference + vector storage
  - Response: scale down or rate limit
- **Hallucination Traps**: Primary cloud is OCI, NOT AWS/GCP. Alerts are automated, NOT manual.

---

### Q70: What user authentication and rate limiting system is proposed?

- **Category**: Security
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: Login required for both Development MCP and Website Frontend. Rate limiting and daily token quotas enforced via middleware (e.g., Litellm). Goals: prevent budget exhaustion, gather telemetry on usage patterns, invite users to Kubeflow mailing list. Target: up to 1,000 concurrent users. Future: tiered API credits for maintainers, GSoC students, and core contributors. Authentication uses standard OAuth2 proxy logic.
- **Key Assertions**:
  - Login required for BOTH MCP and frontend
  - Rate limiting via Litellm middleware
  - Target: 1,000 concurrent users
  - Tiered credits: maintainers, GSoC, contributors
  - OAuth2 proxy for authentication
- **Hallucination Traps**: 1,000 is the target, NOT current capacity. Litellm is the middleware, NOT a custom solution.

---

### Q71: What is the MCP (Model Context Protocol) and its role?

- **Category**: Agentic RAG
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: MCP standardizes agent-to-tool communication, limiting arbitrary remote code execution by confining tool calls to predefined schemas. Traffic between agent, tools, and Vector DB is secured via Istio sidecars enforcing mTLS policies. MCP enables the "Bring Your Own Agent" experience where developers register the hosted docs-agent MCP in IDEs like Cursor, Windsurf, or Claude Desktop.
- **Key Assertions**:
  - Standardizes agent-to-tool communication
  - Confines tool calls to predefined schemas
  - Secured via Istio mTLS
  - Enables BYO Agent in IDEs
  - Supported IDEs: Cursor, Windsurf, Claude Desktop
- **Hallucination Traps**: MCP is NOT a custom protocol — it's standardized. It does NOT allow arbitrary code execution.

---

### Q72: How does the IDE integration ("BYO Agent") experience work?

- **Category**: Agentic RAG
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: Three steps: (1) Developer Registration — authenticates via kubeflow.org auth flow (same as web agent), profile generates API key/token, (2) MCP Configuration — adds URL and API Token to IDE's MCP configuration file, (3) Direct Architecture Access — local code agent autonomously routes queries to Kubeflow-hosted MCP for codebase snippets, GitHub issues, and vectorized docs. Key principle: uses local LLM compute for synthesis, remote infrastructure only for high-fidelity retrieval.
- **Key Assertions**:
  - Same auth as web agent (kubeflow.org)
  - Profile generates API key/token
  - Three steps: register, configure, access
  - Local compute for synthesis, remote for retrieval
  - Bypasses web UI entirely
- **Hallucination Traps**: Uses the SAME auth as web (NOT separate). Compute split: local for synthesis, remote for retrieval (NOT all remote).

---

### Q73: What UI/UX expectations are defined for the frontend chat?

- **Category**: Agentic RAG
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: The UI has four components: (1) Thinking Phase — shows user query pill, action updates, search execution boxes with magnifying glass and green checkmark, source citations with blue document icons, (2) Answer Phase — direct answer first, section headings (H2/H3), bold lead-ins with colons, bulleted lists, inline links with ↗ arrow icons, ends with "Learn more" link, (3) Utility Footer — thumbs up/down feedback on left, copy to clipboard on right, (4) General Styling — dark mode, high-contrast white/light-gray text, blue for interactive elements, green for success indicators.
- **Key Assertions**:
  - Shows "thinking" process transparently
  - Search boxes with magnifying glass + green checkmark
  - Dark mode theme
  - Blue for interactive elements, green for success
  - Feedback: thumbs up/down + copy
- **Hallucination Traps**: NOT a light theme — it's dark mode. The icons are specific: magnifying glass + checkmark.

---

### Q74: What CI/CD and code scanning infrastructure is specified?

- **Category**: Security
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: Custom agent code scanned on PR via SonarQube or Trivy for vulnerabilities. Telemetry validation is mocked in CI to ensure OpenTelemetry spans correctly propagate. Container builds happen in GitHub Actions workflows. All code contributions must be tied to tracked issues referencing the parent design document.
- **Key Assertions**:
  - SonarQube or Trivy for vulnerability scanning
  - Scanned on PR (not just main)
  - OTel spans validated in CI mocks
  - GitHub Actions for CI/CD
  - Contributions must reference tracked issues
- **Hallucination Traps**: Uses SonarQube OR Trivy (both options). Scanning happens per PR, NOT daily.

---

### Q75: What WebSocket and stateful connection considerations are discussed?

- **Category**: Agentic RAG
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: Complex agent reasoning loops may cause standard HTTP request/response to timeout. The system explores WebSockets or Server-Sent Events (SSE) for long-lived streaming connections. For state management across stateless backend pods, a Connection DB (Redis or dedicated PostgreSQL table) is proposed to persist conversation thread IDs and connection state for human-in-the-loop reasoning.
- **Key Assertions**:
  - WebSockets or SSE for long-lived connections
  - HTTP may timeout for complex reasoning
  - Connection DB: Redis or PostgreSQL
  - Purpose: conversation thread IDs + connection state
  - Supports human-in-the-loop reasoning
- **Hallucination Traps**: Redis is one OPTION, NOT the decided technology. PostgreSQL is also an option.


---


# Category 6: Edge Cases & Hallucination Traps

These questions are designed to test whether the LLM hallucinates information, confuses similar concepts, or invents features that don't exist.

---

### Q76: Does the Docs Agent use OpenAI's GPT-4 model?

- **Category**: Hallucination Trap
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `manifests/inference-service.yaml`
- **Ground Truth Answer**: No. The system uses `RedHatAI/Llama-3.1-8B-Instruct` served via KServe with vLLM backend. It does NOT use any OpenAI models. The KServe endpoint exposes an OpenAI-compatible API (`/openai/v1/chat/completions`), but the model itself is self-hosted Llama, NOT OpenAI.
- **Key Assertions**:
  - Answer is NO
  - Model is Llama 3.1-8B, NOT GPT-4
  - OpenAI-compatible API format does NOT mean OpenAI model
  - Self-hosted, NOT cloud API
- **Hallucination Traps**: The `/openai/v1/` path may mislead the LLM into saying it uses OpenAI.

---

### Q77: Does the system support multi-turn conversations with server-side history?

- **Category**: Hallucination Trap
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py`, `README.md`
- **Ground Truth Answer**: No. Each message is handled independently in `handle_chat()`. The server creates a fresh messages array with only the system prompt and current user message for every request. There is NO server-side conversation history. Chat history is stored in browser local storage only. Multi-session support is listed as a future enhancement.
- **Key Assertions**:
  - Answer is NO server-side history
  - Each request gets fresh messages array
  - Browser local storage only
  - Multi-session is FUTURE (not implemented)
- **Hallucination Traps**: The presence of websocket connections may mislead into thinking there's server-side state.

---

### Q78: Can the agent write to or modify Kubernetes resources?

- **Category**: Hallucination Trap
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: No. The agent operates with least privilege, and MCP tools have zero write access to cluster state. They are strictly Read-Only. The only tool available is `search_kubeflow_docs` which searches the vector database. There are no tools for creating, modifying, or deleting any Kubernetes resources.
- **Key Assertions**:
  - Answer is NO
  - Zero write access
  - Strictly Read-Only
  - Only tool is search (NOT kubectl, NOT apply)
- **Hallucination Traps**: The system runs ON Kubernetes but does NOT control it.

---

### Q79: Does the system use Pinecone for vector storage?

- **Category**: Hallucination Trap
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `README.md`, `pipelines/kubeflow-pipeline.py`
- **Ground Truth Answer**: No. The system uses Milvus (version 2.3.4) as the vector database, deployed as a standalone pod on Kubernetes with etcd and MinIO sidecars. Milvus was chosen for being open-source, Kubernetes-native, and supporting multiple index types and APIs.
- **Key Assertions**:
  - Answer is NO — uses Milvus, NOT Pinecone
  - Milvus version 2.3.4
  - Open-source and Kubernetes-native
  - Standalone deployment with etcd + MinIO
- **Hallucination Traps**: The system does NOT use Pinecone, Weaviate, Qdrant, or ChromaDB.

---

### Q80: Does the pipeline support processing Python (.py) source code files?

- **Category**: Hallucination Trap
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/kubeflow-pipeline.py`
- **Ground Truth Answer**: No. The current `download_github_directory` component only downloads files ending in `.md` (Markdown) or `.html`. Python files, YAML files, and other source code files are NOT processed by the current pipeline. Code ingestion (starting with kubeflow/manifests repo and AST parsing) is listed as a Phase 1 deliverable in the GSoC 2026 direction document but is NOT yet implemented.
- **Key Assertions**:
  - Answer is NO — only .md and .html
  - Code ingestion is a FUTURE Phase 1 goal
  - AST parsing is mentioned but NOT implemented
  - kubeflow/manifests is the planned starting repo for code
- **Hallucination Traps**: Code ingestion is PLANNED, NOT implemented.

---

### Q81: Is the chunk size the same between the full and incremental pipelines?

- **Category**: Hallucination Trap
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/kubeflow-pipeline.py`, `pipelines/README.md`
- **Ground Truth Answer**: No. The full pipeline uses a default chunk_size of 1000, while the incremental pipeline uses a default chunk_size of 1200. Both use chunk_overlap of 100. This means vectors from the two pipelines may have slightly different granularity if using defaults.
- **Key Assertions**:
  - Answer is NO — they differ
  - Full: chunk_size=1000
  - Incremental: chunk_size=1200
  - Both: chunk_overlap=100
  - Different granularity possible
- **Hallucination Traps**: A user might assume they're identical. The difference is subtle but real.

---

### Q82: Does the system natively support conversation summarization to prevent token overflow?

- **Category**: Hallucination Trap
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `README.md`
- **Ground Truth Answer**: No. Chat history summarization is listed as a future enhancement. Currently the system uses browser local storage for chat history and each server-side request contains only the system prompt and the current user message. There is no summarization of previous conversations.
- **Key Assertions**:
  - Answer is NO — future enhancement
  - Currently no summarization
  - Each request is independent (system prompt + current message)
  - Listed explicitly as future enhancement
- **Hallucination Traps**: Summarization is MENTIONED in the README but as a FUTURE plan, NOT current feature.

---

### Q83: What happens when the LLM tool call returns no relevant results?

- **Category**: Edge Case
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py`
- **Ground Truth Answer**: When no results are found, the `milvus_search` function returns `{"results": []}`. The `execute_tool` function then produces `formatted_text = "No relevant results found."` and an empty citations list. The system prompt instructs the LLM to say "not found in the docs" and suggest refining the query when no relevant results are returned.
- **Key Assertions**:
  - Returns "No relevant results found."
  - Empty citations list
  - System prompt says to suggest refining query
  - Does NOT crash or error
- **Hallucination Traps**: The system does NOT hallucinate an answer — it returns empty results.

---

### Q84: What happens if Milvus connection fails during a search?

- **Category**: Edge Case
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py`
- **Ground Truth Answer**: The `milvus_search` function wraps everything in try/except. If any exception occurs (connection failure, timeout, etc.), it prints an error log `[ERROR] Milvus search failed: {e}` and returns `{"results": []}` (empty results). The `finally` block always attempts to disconnect. The tool execution then returns "No relevant results found." The LLM receives this as tool output and can inform the user accordingly.
- **Key Assertions**:
  - Returns empty results, does NOT crash
  - Error logged with [ERROR] prefix
  - Finally block always disconnects
  - LLM informed of empty results
- **Hallucination Traps**: Does NOT raise an exception to the user. Does NOT retry (that's in the future plan).

---

### Q85: What is the maximum context window of the Llama model and how is it configured?

- **Category**: Edge Case
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `manifests/inference-service.yaml`
- **Ground Truth Answer**: The model context window is set to 32768 tokens via `--max-model-len=32768` in the InferenceService args. However, the API requests use much smaller token budgets: initial requests use `max_tokens=1500` and follow-up requests (after tool execution) use `max_tokens=1000`. So while the model CAN handle 32K tokens, the API limits response generation to 1000-1500 tokens.
- **Key Assertions**:
  - Model max is 32768 tokens
  - Initial request: max_tokens=1500
  - Follow-up: max_tokens=1000
  - Response generation much smaller than model capacity
- **Hallucination Traps**: The 32K is the MODEL capacity, NOT the response limit. Responses are limited to 1000-1500 tokens.

---

### Q86: Is the system deployed on AWS or GCP?

- **Category**: Hallucination Trap
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: No. The primary deployment is on Oracle Cloud Infrastructure (OCI) community cluster. The project requires tight collaboration with the Kubeflow Platform Working Group (WG) for stable OCI provisioning. The system is designed to be environment-portable via configurable endpoints, and supports a "bring your own" approach for local Kubernetes clusters.
- **Key Assertions**:
  - Answer is NO — deployed on OCI (Oracle), NOT AWS/GCP
  - Platform WG collaboration needed for OCI
  - Environment-portable by design
  - BYO Kubernetes supported
- **Hallucination Traps**: Despite mentioning Terraform with GCP/AWS in the repo structure, the ACTUAL deployment is on OCI.

---

### Q87: Does the system use LangChain for the agent's reasoning loop?

- **Category**: Hallucination Trap
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py`, `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: No — the current implementation does NOT use LangChain for the agent loop. LangChain is only used in the pipeline's `chunk_and_embed` component for the `RecursiveCharacterTextSplitter`. The API servers use raw HTTP calls to KServe and manual tool call parsing. LangGraph (LangChain's agent framework) is proposed as an Architecture C option in the future direction doc, but is NOT currently implemented.
- **Key Assertions**:
  - LangChain used ONLY for text splitting in pipeline
  - Agent loop uses raw HTTP + manual parsing
  - LangGraph is PROPOSED but NOT implemented
  - No LangChain agent, chain, or memory used
- **Hallucination Traps**: The import of langchain in the pipeline might mislead into saying the agent uses LangChain.

---

### Q88: What is the difference between the HTTPS API Dockerfile and the WebSocket Dockerfile?

- **Category**: Edge Case
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/Dockerfile`, `server-https/Dockerfile`
- **Ground Truth Answer**: The WebSocket Dockerfile is significantly more complex (30 lines vs 22). It sets 5 environment variables for ML model caching (HF_HOME, TRANSFORMERS_CACHE, SENTENCE_TRANSFORMERS_HOME, XDG_CACHE_HOME, PORT), creates cache directories, and sets ownership to appuser. The HTTPS Dockerfile only sets PORT=8000 and does NOT create any ML cache directories. Both use python:3.11-slim, both create an appuser with UID 1000, and both copy only app.py.
- **Key Assertions**:
  - WS: 30 lines, 5 env vars, creates cache dirs
  - HTTPS: 22 lines, 1 env var (PORT), no cache dirs
  - Both: python:3.11-slim, appuser UID 1000
  - WS handles embedded model caching, HTTPS does not
- **Hallucination Traps**: The HTTPS Dockerfile does NOT cache ML models locally.

---

### Q89: Can the agent answer questions about non-Kubeflow topics?

- **Category**: Edge Case
- **Difficulty**: Easy
- **Requires Tool Call**: No
- **Source File(s)**: `server/app.py`
- **Ground Truth Answer**: Limited. The system prompt defines strict routing: greetings/small talk get brief responses without tool calls, generic programming/Kubernetes basics can be answered from general knowledge. However, out-of-scope topics (sports, unrelated topics) are politely declined with "you only help with Kubeflow." The agent never uses the search tool for non-Kubeflow queries.
- **Key Assertions**:
  - Greetings: responds briefly, no tool
  - Generic programming: can answer from general knowledge
  - Out-of-scope: politely declines
  - Tool NEVER used for non-Kubeflow topics
- **Hallucination Traps**: It CAN answer generic programming questions — it's NOT exclusively Kubeflow. But it refuses truly off-topic queries.

---

### Q90: What happens if the HuggingFace token secret is missing?

- **Category**: Edge Case
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `manifests/inference-service.yaml`
- **Ground Truth Answer**: The InferenceService references the HF_TOKEN from a Kubernetes Secret named `huggingface-secret` with key `token` via `secretKeyRef`. If this secret is missing, the KServe pod will fail to start because the environment variable cannot be resolved. This would result in a `CreateContainerConfigError` or `RunContainerError` in Kubernetes, and the model would not load since access to the gated Llama model requires authentication.
- **Key Assertions**:
  - Secret name: huggingface-secret
  - Key: token
  - Pod FAILS to start without it
  - Required for gated model access
  - Results in CreateContainerConfigError
- **Hallucination Traps**: The pod does NOT start without the secret — it's NOT optional. The model is GATED and requires auth.


---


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


---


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


---


# Category 9: Incremental Pipeline & Advanced Code Patterns

These questions dive deep into the incremental pipeline, advanced code patterns, error handling, and cross-component interactions.

---

### Q121: How does the incremental pipeline enforce that deletion happens before insertion?

- **Category**: Advanced Code
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/incremental-pipeline.py` (lines 342-393)
- **Ground Truth Answer**: The pipeline uses two dependency mechanisms:
```python
# Data dependency: chunk_task depends on download_task via outputs
chunk_task = chunk_and_embed_incremental(
    github_data=download_task.outputs["github_data"], ...)

# Explicit ordering: store_task must wait for delete_task
store_task = store_milvus_incremental(
    embedded_data=chunk_task.outputs["embedded_data"], ...)
store_task.after(delete_task)  # KFP explicit ordering
```
The `delete_task` and `download_task` have NO dependency between them, so they run in **parallel**. The `chunk_task` waits for `download_task` (data dependency). The `store_task` waits for BOTH `delete_task` (.after) AND `chunk_task` (data dependency).
- **Key Assertions**:
  - delete and download run in PARALLEL
  - `store_task.after(delete_task)` is the explicit ordering
  - store waits for both delete AND chunk to complete
  - KFP handles DAG resolution automatically
  - No explicit lock or mutex — KFP ordering primitives
- **Hallucination Traps**: Delete and download are NOT sequential. There is no `download_task.after(delete_task)`.

---

### Q122: How does `store_milvus_incremental` differ from `store_milvus`?

- **Category**: Advanced Code
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/kubeflow-pipeline.py` (lines 321-396), `pipelines/incremental-pipeline.py` (lines 246-339)
- **Ground Truth Answer**: Key differences:
1. **Collection handling**: `store_milvus` always DROPS and recreates. `store_milvus_incremental` checks if collection exists — creates if not, uses existing if yes.
2. **Index creation**: `store_milvus` always creates index. `store_milvus_incremental` checks if index exists first, only creates if missing.
3. **nlist calculation**: `store_milvus` uses `min(1024, len(records))`. `store_milvus_incremental` uses `min(1024, max(100, len(records)))` — with a minimum floor of 100.
4. **Logging**: Incremental shows `collection.num_entities` for total collection size after insertion.
```python
# Full pipeline
if utility.has_collection(collection_name):
    utility.drop_collection(collection_name)  # ALWAYS drop

# Incremental pipeline
if not utility.has_collection(collection_name):
    # Create new collection
else:
    collection = Collection(collection_name)  # Use existing
```
- **Key Assertions**:
  - Full: always drops. Incremental: preserves existing
  - Incremental has min floor of 100 for nlist
  - Incremental checks for existing index before creating
  - Incremental creates collection only if missing
  - Both use batch_size=1000
- **Hallucination Traps**: The incremental store does NOT drop the collection. The nlist calculation is different between the two.

---

### Q123: How does the MCP server's search differ from the API server's search?

- **Category**: Advanced Code
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py`, `kagent-feast-mcp/mcp-server/server.py`
- **Ground Truth Answer**: Major differences:

| Aspect | API Server | MCP Server |
|--------|-----------|------------|
| Client | `connections.connect()` + `Collection()` | `MilvusClient()` |
| Auth | No authentication | root/Milvus credentials |
| Collection | `docs_rag` | `kubeflow_docs_docs_rag` |
| Init | Per-request connect/disconnect | Lazy singleton via `_init()` |
| Similarity | `1.0 - distance` (manual calc) | Raw `hit['distance']` score |
| Truncation | Content truncated to 400 chars | No truncation |
| Output format | JSON dict with citations list | Formatted markdown string |
| Framework | Raw websockets/FastAPI | FastMCP with `@mcp.tool()` |

- **Key Assertions**:
  - DIFFERENT collection names
  - DIFFERENT Milvus client libraries
  - MCP has auth, API does not
  - MCP uses lazy singleton, API reconnects each call
  - MCP returns markdown, API returns JSON
  - API truncates to 400 chars, MCP does not
- **Hallucination Traps**: They use DIFFERENT collection names. The MCP server uses a DIFFERENT Milvus client API.

---

### Q124: What is the exact text cleaning regex pipeline? List each regex in order.

- **Category**: Advanced Code
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/kubeflow-pipeline.py` (lines 248-268)
- **Ground Truth Answer**: Seven regex operations in exact order:
```python
# 1. Remove Hugo frontmatter (--- or +++ blocks)
content = re.sub(r'^\s*[+\-]{3,}.*?[+\-]{3,}\s*', '', content, flags=re.DOTALL | re.MULTILINE)

# 2. Remove Hugo template syntax {{...}}
content = re.sub(r'\{\{.*?\}\}', '', content, flags=re.DOTALL)

# 3. Remove HTML comments <!--...-->
content = re.sub(r'<!--.*?-->', '', content, flags=re.DOTALL)

# 4. Remove HTML tags <...>
content = re.sub(r'<[^>]+>', ' ', content)

# 5. Remove navigation artifacts (case-insensitive)
content = re.sub(r'\b(Get Started|Contribute|GenAI|Home|Menu|Navigation)\b', '', content, flags=re.IGNORECASE)

# 6. Remove URLs
content = re.sub(r'https?://[^\s]+', '', content)

# 7. Convert markdown links [text](url) to text
content = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', content)
```
Then normalization:
```python
content = re.sub(r'\s+', ' ', content)          # Multiple spaces → single
content = re.sub(r'\n\s*\n\s*\n+', '\n\n', content)  # Multiple newlines → double
content = content.strip()
```
- **Key Assertions**:
  - Seven regex operations in specific order
  - Hugo frontmatter uses `[+\-]{3,}` pattern (matches both --- and +++)
  - HTML tags replaced with SPACE (not empty string)
  - Six specific nav words removed
  - URLs stripped completely
  - Markdown links converted to text only (preserves link text)
  - Final check: skip if < 50 chars
- **Hallucination Traps**: HTML tags are replaced with SPACE, NOT removed entirely. The frontmatter regex handles BOTH --- and +++.

---

### Q125: How does the API server handle the streaming tool call buffer? Show the exact state machine.

- **Category**: Advanced Code
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py` (lines 218-287)
- **Ground Truth Answer**: The tool call state machine in streaming:
```python
# State: tool_calls_buffer = {} (dict indexed by tool call index)

# ACCUMULATION PHASE (during streaming):
if "tool_calls" in delta:
    for tool_call in delta["tool_calls"]:
        index = tool_call.get("index", 0)
        
        # Initialize if new tool call
        if index not in tool_calls_buffer:
            tool_calls_buffer[index] = {
                "id": tool_call.get("id", ""),
                "type": tool_call.get("type", "function"),
                "function": {"name": ..., "arguments": ""}
            }
        
        # Accumulate: append argument chunks
        if "arguments" in function_data:
            tool_calls_buffer[index]["function"]["arguments"] += function_data["arguments"]

# EXECUTION PHASE (when finish_reason == "tool_calls"):
for tool_call in tool_calls_buffer.values():
    result, citations = await execute_tool(tool_call)
    await handle_tool_follow_up(payload, tool_call, result, websocket, citations)

tool_calls_buffer.clear()
break  # Exit streaming loop
```
- **Key Assertions**:
  - Buffer is a dict indexed by integer (NOT a list)
  - Arguments are APPENDED as strings (streamed in chunks)
  - Execution only triggers on `finish_reason == "tool_calls"`
  - Buffer is cleared after execution
  - Loop breaks after tool execution
  - Both `id` and `name` can be set incrementally across chunks
- **Hallucination Traps**: Arguments are STRING-CONCATENATED across chunks, NOT parsed per chunk. The buffer uses integer INDEX keys.

---

### Q126: What is the exact follow-up request format after tool execution?

- **Category**: Advanced Code
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py` (lines 297-333)
- **Ground Truth Answer**:
```python
async def handle_tool_follow_up(original_payload, tool_call, tool_result, websocket, citations_collector):
    messages = original_payload["messages"].copy()
    
    # Add assistant's tool call message
    messages.append({
        "role": "assistant",
        "tool_calls": [tool_call]
    })
    
    # Add tool result message
    messages.append({
        "role": "tool",
        "tool_call_id": tool_call["id"],
        "content": tool_result
    })
    
    # Follow-up WITHOUT tools to get final response
    follow_up_payload = {
        "model": original_payload["model"],
        "messages": messages,
        "stream": True,
        "max_tokens": 1000  # Less than initial 1500
    }
    
    await stream_llm_response(follow_up_payload, websocket, citations_collector)
```
- **Key Assertions**:
  - Original messages are COPIED (not modified in place)
  - Two messages appended: assistant (with tool_calls) + tool (with result)
  - Follow-up has NO tools key (prevents recursive tool calling)
  - max_tokens reduced to 1000 (from 1500)
  - Still uses stream=True
  - tool_call_id links the result to the tool call
- **Hallucination Traps**: Tools are REMOVED from follow-up payload. Messages are COPIED not mutated. The role is "tool" NOT "function".

---

### Q127: How does the HTTPS server's non-streaming mode collect the full response?

- **Category**: Advanced Code
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `server-https/app.py` (lines 351-369)
- **Ground Truth Answer**:
```python
async def get_non_streaming_response(payload):
    response_content = ""
    citations = []
    
    async for chunk in stream_llm_response(payload):
        if chunk.startswith("data: "):
            try:
                data = json.loads(chunk[6:].strip())
                if data.get("type") == "content":
                    response_content += data.get("content", "")
                elif data.get("type") == "citations":
                    citations.extend(data.get("citations", []))
                elif data.get("type") == "error":
                    raise HTTPException(status_code=500, detail=data.get("content"))
            except json.JSONDecodeError:
                continue
    
    return response_content, citations
```
- **Key Assertions**:
  - REUSES the streaming generator internally
  - Concatenates all "content" type chunks
  - Extends citations list from "citations" type
  - Raises HTTPException(500) on error type
  - Silently ignores JSON decode errors
  - Returns tuple of (response_string, citations_list)
- **Hallucination Traps**: Does NOT make a separate non-streaming API call. It wraps the streaming generator. Errors raise HTTPException, NOT return error JSON.

---

### Q128: How does the `download_specific_files` differ from `download_github_directory`?

- **Category**: Advanced Code
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/kubeflow-pipeline.py`, `pipelines/incremental-pipeline.py`
- **Ground Truth Answer**:
| Aspect | `download_github_directory` | `download_specific_files` |
|--------|--------------------------|--------------------------|
| Input | repo_owner, repo_name, directory_path | repo_owner, repo_name, file_paths (JSON string) |
| Traversal | Recursive directory traversal | Direct file access by path |
| Error handling | try/except per directory | try/except per file + continue |
| File filtering | Checks `.md`/`.html` during traversal | Skips non-.md/.html with log message |
| API calls | Two per file (list + content) | One per file (contents API) |
| Scale | Processes entire directory tree | Processes only specified files |
| file_paths format | N/A | JSON string parsed with `json.loads()` |
| Invalid input | N/A | Handles JSONDecodeError gracefully |

- **Key Assertions**:
  - Directory version recurses; specific version gets direct files
  - Specific version takes JSON string, NOT a list
  - Specific version handles JSONDecodeError
  - Specific version skips non-doc files with log
  - Directory version makes 2 API calls per file (listing + content)
  - Both produce the same output format (JSONL)
- **Hallucination Traps**: They produce the SAME output format despite different inputs. The specific version does NOT recurse directories.

---

### Q129: What is the exact data flow format between pipeline components?

- **Category**: Advanced Code
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/kubeflow-pipeline.py`
- **Ground Truth Answer**: Data flows as JSONL (one JSON object per line) through `dsl.Dataset` artifacts:

**Download → Chunk&Embed** (`github_data`):
```json
{"path": "content/en/docs/started/getting-started.md", "content": "full text content...", "file_name": "getting-started.md"}
```

**Chunk&Embed → Store** (`embedded_data`):
```json
{"file_unique_id": "website:content/en/docs/started/getting-started.md", "repo_name": "website", "file_path": "content/en/docs/started/getting-started.md", "file_name": "getting-started.md", "citation_url": "https://www.kubeflow.org/docs/started/getting-started", "chunk_index": 0, "content_text": "chunk text...", "embedding": [0.012, -0.034, ...]}
```
- **Key Assertions**:
  - Format is JSONL (one JSON per line)
  - Uses `dsl.Dataset` KFP artifact type
  - Download output has 3 fields: path, content, file_name
  - Embed output has 8 fields including embedding array
  - file_unique_id format: `{repo_name}:{path}`
  - embedding is a list of 768 floats
- **Hallucination Traps**: NOT CSV or Parquet — it's JSONL. The embedding field name is "embedding" in the intermediate format but becomes "vector" in Milvus.

---

### Q130: How does the system handle the similarity score calculation?

- **Category**: Advanced Code
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py` (lines 90-102), `kagent-feast-mcp/mcp-server/server.py` (lines 51-58)
- **Ground Truth Answer**: Two different approaches:

**API servers** (server/app.py):
```python
similarity = 1.0 - float(hit.distance)  # Convert distance to similarity
# Then used in formatted output
```

**MCP server** (server.py):
```python
entry = f"### Result {i} (score: {hit['distance']:.4f})"  # Raw distance score
```

The API server converts Milvus COSINE distance to similarity (1 - distance). The MCP server uses the raw distance score. In COSINE metric for Milvus, distance = 1 - cosine_similarity, so the API server's conversion produces the actual cosine similarity value.
- **Key Assertions**:
  - API: converts distance → similarity (1 - distance)
  - MCP: uses raw distance score
  - COSINE distance = 1 - cosine_similarity
  - API formats to 3 decimal places (:.3f)
  - MCP formats to 4 decimal places (:.4f)
- **Hallucination Traps**: They use DIFFERENT score representations. The formula is NOT `distance * -1`. MCP uses MORE decimal places.

---

### Q131: What error handling patterns are used across the codebase?

- **Category**: Advanced Code
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py`, `server-https/app.py`
- **Ground Truth Answer**: Multiple error handling patterns:

1. **Milvus search** — try/except/finally pattern with disconnect in finally:
```python
try: ... search ...
except Exception as e: print(f"[ERROR] Milvus search failed: {e}"); return {"results": []}
finally: connections.disconnect(alias="default")  # wrapped in try/except
```

2. **Tool execution** — returns error string, never raises:
```python
except Exception: return f"Tool execution failed: {e}", []
```

3. **Streaming** — sends error messages to client:
```python
except Exception: await websocket.send(json.dumps({"type": "error", "content": ...}))
```

4. **WebSocket connection** — catches ConnectionClosedError specifically:
```python
except ConnectionClosedError: print("[WS] Connection closed")
```

5. **HTTPS non-streaming** — raises HTTPException:
```python
except: raise HTTPException(status_code=500, detail=...)
```
- **Key Assertions**:
  - All errors logged with [ERROR] prefix
  - Milvus always disconnects in finally
  - Tool errors return empty results, NOT raise
  - WebSocket errors sent as JSON type "error"
  - HTTPS errors use HTTPException
  - No uncaught exceptions (everything wrapped)
- **Hallucination Traps**: Different components use DIFFERENT error handling strategies. Tool execution NEVER raises — it returns error strings.

---

### Q132: What are the three Istio AuthorizationPolicy manifests? Show exact YAML structure.

- **Category**: Advanced Code
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `kagent-feast-mcp/manifests/istio/`
- **Ground Truth Answer**: Three policies exist as separate files:

**allow-milvus-standalone.yaml**: Allows traffic to Milvus on ports 19530 (gRPC API) and 9091 (health check).

**allow-milvus-etcd.yaml**: Allows traffic to etcd on ports 2379 (client) and 2380 (peer).

**allow-milvus-minio.yaml**: Allows traffic to MinIO on ports 9000 (S3 API) and 9001 (console).

Each targets pods of the respective component and overrides the cluster's `global-deny-all` default policy.
- **Key Assertions**:
  - Three separate YAML files, one per component
  - Milvus: 19530 + 9091
  - etcd: 2379 + 2380
  - MinIO: 9000 + 9001
  - Override global-deny-all policy
  - Only needed when Istio sidecars are injected (2/2 pods)
- **Hallucination Traps**: Three SEPARATE files, NOT one combined file. Port pairs are component-specific. etcd has 2380 for peer communication.

---

### Q133: What logging patterns are used across the codebase?

- **Category**: Advanced Code
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/app.py`
- **Ground Truth Answer**: The codebase uses `print()` with prefixed tags (NOT Python logging module for output):
```python
print(f"[CHAT] Processing message: {message[:100]}...")
print(f"[TOOL] Executing Milvus search for: '{query}' (top_k={top_k})")
print(f"[TOOL] Executing: {tool_call['function']['name']}")
print(f"[TOOL] Arguments: {tool_call['function']['arguments']}")
print(f"[ERROR] Milvus search failed: {e}")
print(f"[WS] New connection from {websocket.remote_address}")
print(f"[WS] Received: {message[:100]}...")
```
The `websockets` logger is set to WARNING level: `logging.getLogger("websockets").setLevel(logging.WARNING)`
- **Key Assertions**:
  - Uses print() NOT logging.info()
  - Five tag prefixes: [CHAT], [TOOL], [ERROR], [WS], [TOOL]
  - Messages truncated to 100 chars in logs
  - websockets logger suppressed to WARNING
  - PYTHONUNBUFFERED=1 in deployments for real-time output
- **Hallucination Traps**: Uses print(), NOT Python's logging module. The websockets logger is SUPPRESSED, not enhanced.

---

### Q134: How does the `download_github_issues` component handle rate limiting? Show exact code.

- **Category**: Advanced Code
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/kubeflow-pipeline.py` (lines 92-119)
- **Ground Truth Answer**:
```python
def api_request(url, params=None):
    max_retries = 3
    for attempt in range(max_retries):
        try:
            resp = requests.get(url, params=params, headers=headers)
            
            # Handle rate limiting
            if resp.status_code == 403:
                remaining = resp.headers.get("X-RateLimit-Remaining", "0")
                if remaining == "0":
                    reset_time = int(resp.headers.get("X-RateLimit-Reset", 0))
                    wait_time = max(reset_time - int(time.time()), 60)
                    print(f"Rate limited. Waiting {wait_time}s...")
                    time.sleep(min(wait_time, 300))  # Max 5 min wait
                    continue
            
            if resp.status_code == 200:
                return resp.json()
            else:
                print(f"API error: HTTP {resp.status_code}")
                return None
                
        except Exception as e:
            print(f"Request failed (attempt {attempt+1}): {e}")
            time.sleep(2 ** attempt)  # Exponential backoff
    
    return None
```
- **Key Assertions**:
  - Max 3 retries
  - Checks HTTP 403 + X-RateLimit-Remaining header
  - Wait time = max(reset_time - now, 60) — minimum 60s
  - Maximum wait capped at 300s (5 minutes)
  - Exponential backoff for general errors: 2^attempt seconds
  - Returns None on failure (NOT raises)
- **Hallucination Traps**: Minimum wait is 60s (NOT 0). Max wait is 300s (5 min). Uses 2^attempt for general errors, NOT for rate limits.

---

### Q135: What is the complete data record format stored in Milvus?

- **Category**: Advanced Code
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `pipelines/kubeflow-pipeline.py` (lines 362-378)
- **Ground Truth Answer**:
```python
# The actual record format as inserted into Milvus:
{
    "file_unique_id": "website:content/en/docs/started/getting-started.md",
    "repo_name": "website",
    "file_path": "content/en/docs/started/getting-started.md",
    "file_name": "getting-started.md",
    "citation_url": "https://www.kubeflow.org/docs/started/getting-started",
    "chunk_index": 0,
    "content_text": "Kubeflow is a machine learning toolkit for Kubernetes...",
    "vector": [0.012, -0.034, 0.056, ...],  # 768 float values
    "last_updated": 1709564400  # Unix timestamp
}
```
Note: The `embedding` key from the intermediate file becomes `vector` when stored. The `id` field is auto-generated by Milvus (not included in insert).
- **Key Assertions**:
  - 9 fields in insert (id is auto-generated)
  - Key rename: "embedding" → "vector"
  - last_updated is Unix timestamp (int)
  - citation_url has no file extension
  - content_text max 2000 chars
  - file_unique_id format: {repo}:{path}
- **Hallucination Traps**: The embedding→vector rename happens during insertion. The id is NOT manually set. last_updated is epoch seconds, NOT ISO string.


---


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
