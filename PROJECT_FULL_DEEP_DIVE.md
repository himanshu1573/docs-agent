# Kubeflow Docs-Agent Full Deep Dive

This document is the detailed reference for the current `docs-agent` project state. It is meant to help you understand:

- what this project is
- why it exists
- what has been built so far
- how Phase 1 works internally
- how Phase 2 works internally
- which models, databases, and services are used
- how to install and run everything
- how to verify each part
- what is still missing before this can be called fully production-grade

The goal of this file is to give you one place where you can understand the whole system without jumping between many files first.

---

## 1. What This Project Is

`docs-agent` is a Kubeflow-focused Retrieval-Augmented Generation (RAG) system.

At a high level, it does this:

1. Collects Kubeflow information from trusted sources.
2. Splits that information into chunks.
3. Embeds those chunks into vectors.
4. Stores those vectors in Milvus.
5. Accepts user questions.
6. Decides whether the question is about docs, code/manifests, or both.
7. Retrieves the most relevant chunks.
8. Uses an LLM to generate a grounded answer from those chunks.
9. Returns the answer with citations.

This project is being shaped as a GSoC 2026 Kubeflow reference architecture for agentic RAG.

---

## 2. Why This Project Exists

Kubeflow knowledge is spread across:

- the official website
- multiple component pages
- release and platform docs
- Kubernetes manifests
- configuration files
- code and repo structure

Traditional search often returns low-quality results because:

- it is mostly keyword-based
- it does not understand intent
- it mixes conceptual docs and configuration/code
- it does not produce grounded answers with sources

This project solves that by:

- indexing Kubeflow docs and manifests separately
- using semantic retrieval
- using an agent/router to pick the right collection
- exposing the retrieval layer through an API and MCP
- preparing the system for kagent deployment on Kubernetes

---

## 3. Current Architecture

The project currently has two implemented layers:

1. Phase 1: ingestion and retrieval foundation
2. Phase 2: core agent and routing foundation

### Phase 1

Phase 1 builds the data layer:

- docs ingestion pipeline
- code/manifests ingestion pipeline
- Milvus schemas and deployment
- retrieval validation

### Phase 2

Phase 2 builds the reasoning layer:

- router
- dual retrieval tools
- RAG orchestration
- FastAPI server
- FastMCP server
- kagent manifests
- benchmark and RAGAS scaffolding

---

## 4. Main Data Sources

The current system indexes two main sources:

### 4.1 Kubeflow website

Source:

- `https://www.kubeflow.org`

What is ingested:

- official documentation pages
- component docs
- getting started docs
- architecture docs
- release docs
- tutorials and reference pages

### 4.2 Kubeflow manifests repository

Source:

- `https://github.com/kubeflow/manifests`

What is ingested:

- YAML manifests
- Markdown files
- Python files
- Go files when present

This second source is especially important for:

- deployments
- Kustomize overlays
- Kubernetes resources
- configuration troubleshooting

---

## 5. Repository Areas and Their Purpose

### 5.1 `pipelines/`

This contains the ingestion logic from Phase 1.

Important files:

- [pipelines/docs_ingestion/pipeline.py](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/docs_ingestion/pipeline.py)
- [pipelines/code_ingestion/pipeline.py](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/code_ingestion/pipeline.py)
- [pipelines/shared/embedding_utils.py](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/shared/embedding_utils.py)
- [pipelines/shared/milvus_utils.py](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/shared/milvus_utils.py)
- [pipelines/shared/retrieval_strategy.py](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/shared/retrieval_strategy.py)

### 5.2 `backend/`

This contains the Milvus deployment and schema definitions.

Important files:

- [backend/docker-compose.yaml](/Users/himanshup/gsoc_kubeflow/docs-agent/backend/docker-compose.yaml)
- [backend/manifests/milvus-standalone.yaml](/Users/himanshup/gsoc_kubeflow/docs-agent/backend/manifests/milvus-standalone.yaml)
- [backend/schemas/docs_collection_schema.py](/Users/himanshup/gsoc_kubeflow/docs-agent/backend/schemas/docs_collection_schema.py)
- [backend/schemas/code_collection_schema.py](/Users/himanshup/gsoc_kubeflow/docs-agent/backend/schemas/code_collection_schema.py)

### 5.3 `validation/`

This contains Phase 1 retrieval evaluation.

Important files:

- [validation/golden_dataset.csv](/Users/himanshup/gsoc_kubeflow/docs-agent/validation/golden_dataset.csv)
- [validation/golden_dataset_validator.py](/Users/himanshup/gsoc_kubeflow/docs-agent/validation/golden_dataset_validator.py)

### 5.4 `agent/`

This contains Phase 2.

Important files:

- [agent/core/router.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/core/router.py)
- [agent/core/rag_agent.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/core/rag_agent.py)
- [agent/core/server.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/core/server.py)
- [agent/tools/search_docs_tool.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/tools/search_docs_tool.py)
- [agent/tools/search_code_tool.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/tools/search_code_tool.py)
- [agent/tools/mcp_server.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/tools/mcp_server.py)
- [agent/tests/run_benchmark.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/tests/run_benchmark.py)
- [agent/tests/ragas_eval.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/tests/ragas_eval.py)
- [agent/kagent/agent-crd.yaml](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/kagent/agent-crd.yaml)
- [agent/kserve/inference-service.yaml](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/kserve/inference-service.yaml)

---

## 6. Phase 1 Deep Dive

Phase 1 is the foundation. Without it, Phase 2 has nothing to retrieve.

### 6.1 Docs ingestion pipeline

The docs pipeline performs:

1. Crawl the Kubeflow site.
2. Extract the meaningful article content.
3. Preserve heading structure.
4. Chunk the content.
5. Embed the chunks.
6. Upsert the chunks into Milvus.

Core files:

- [crawler.py](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/docs_ingestion/components/crawler.py)
- [chunker.py](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/docs_ingestion/components/chunker.py)
- [embedder.py](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/docs_ingestion/components/embedder.py)
- [loader.py](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/docs_ingestion/components/loader.py)

Important behavior:

- sitemap-driven crawling
- internal content extraction
- heading-aware splitting
- token-aware chunk sizing
- retries with backoff
- non-destructive upsert behavior by default

### 6.2 Code/manifests ingestion pipeline

The code pipeline performs:

1. Clone `kubeflow/manifests`.
2. Record commit SHA for provenance.
3. Walk the repo and filter relevant files.
4. Parse files by file type.
5. Create semantically meaningful chunks.
6. Embed those chunks.
7. Upsert them into Milvus.

Core files:

- [repo_cloner.py](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/code_ingestion/components/repo_cloner.py)
- [ast_parser.py](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/code_ingestion/components/ast_parser.py)
- [chunker.py](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/code_ingestion/components/chunker.py)
- [embedder.py](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/code_ingestion/components/embedder.py)
- [loader.py](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/code_ingestion/components/loader.py)

Important behavior:

- YAML is treated as first-class retrieval material
- manifest chunks carry Kubernetes-aware context
- code chunks include file and symbol headers
- commit SHA is preserved
- hybrid reranking improves manifest-heavy retrieval

### 6.3 Shared retrieval helpers

The shared helper layer from Phase 1 is reused by Phase 2.

Important files:

- [embedding_utils.py](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/shared/embedding_utils.py)
- [milvus_utils.py](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/shared/milvus_utils.py)
- [retrieval_strategy.py](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/shared/retrieval_strategy.py)

This gives you:

- one embedding interface
- one Milvus connection/search interface
- one reranking strategy shared between validation and Phase 2 query-time retrieval

---

## 7. Embeddings Used

The default embedding model is:

- `sentence-transformers/all-MiniLM-L6-v2`

Why this model is used:

- lightweight
- cheap for local development
- good enough for technical text and manifests
- 384-dimensional vectors
- easy local execution without paid API dependency

Where this default is defined:

- [pipelines/shared/embedding_utils.py](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/shared/embedding_utils.py)

Supported embedding backends in the shared utility:

- `sentence-transformers/...`
- OpenAI-compatible embedding mode through `openai`

Current default vector dimension:

- `384`

Other dimensions supported by utility logic:

- `768` for some sentence-transformer models
- `1536` for OpenAI text embedding models

Important rule:

The same embedding space must be used for:

- indexing
- query embedding

If you index with one model and query with another, retrieval quality will break.

---

## 8. Vector Database Used

The vector database is:

- Milvus 2.4.x

Why Milvus is used:

- strong ANN support
- Kubernetes-friendly deployment
- good fit for large retrieval collections
- open-source

### 8.1 Local deployment

Local Milvus stack file:

- [backend/docker-compose.yaml](/Users/himanshup/gsoc_kubeflow/docs-agent/backend/docker-compose.yaml)

This stack runs:

- `etcd`
- `minio`
- `milvus`

Ports:

- `19530` for gRPC
- `9091` for HTTP/health
- `9001` for MinIO console

### 8.2 Kubernetes deployment

Kubernetes manifest:

- [milvus-standalone.yaml](/Users/himanshup/gsoc_kubeflow/docs-agent/backend/manifests/milvus-standalone.yaml)

Key configuration:

- standalone mode
- `milvusdb/milvus:v2.4.0`
- PVC: `20Gi`
- requests: `2 CPU`, `4Gi RAM`
- limits: `4 CPU`, `8Gi RAM`

---

## 9. Milvus Collections and Schemas

There are two primary collections.

### 9.1 `docs_collection`

Schema file:

- [docs_collection_schema.py](/Users/himanshup/gsoc_kubeflow/docs-agent/backend/schemas/docs_collection_schema.py)

Fields:

- `chunk_id`
- `source_url`
- `page_title`
- `heading`
- `section`
- `chunk_text`
- `token_count`
- `chunk_index`
- `crawled_at`
- `embedding`

Index:

- `HNSW`
- metric: `COSINE`
- params: `M=16`, `efConstruction=200`

### 9.2 `code_collection`

Schema file:

- [code_collection_schema.py](/Users/himanshup/gsoc_kubeflow/docs-agent/backend/schemas/code_collection_schema.py)

Fields:

- `chunk_id`
- `file_path`
- `extension`
- `language`
- `symbol_name`
- `folder_context`
- `chunk_text`
- `start_line`
- `end_line`
- `commit_sha`
- `embedding`

Index:

- `HNSW`
- metric: `COSINE`
- params: `M=16`, `efConstruction=200`

---

## 10. Retrieval Strategy

The project does not rely on raw vector similarity alone.

It also uses hybrid reranking in:

- [retrieval_strategy.py](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/shared/retrieval_strategy.py)

This strategy adds:

- query expansion
- docs/code preference hints
- path alias hints
- keyword/path boosts
- rerank score computation on top of Milvus search results

This is especially helpful for:

- YAML-heavy questions
- Kustomize questions
- infrastructure/config queries

---

## 11. Phase 1 Validation

Validation file:

- [validation/golden_dataset_validator.py](/Users/himanshup/gsoc_kubeflow/docs-agent/validation/golden_dataset_validator.py)

Dataset:

- [golden_dataset.csv](/Users/himanshup/gsoc_kubeflow/docs-agent/validation/golden_dataset.csv)

What it measures:

- retrieval precision
- whether the correct source appears in top-k
- per-file-type retrieval quality

Latest strong strict result already recorded in:

- [run_20260320_202538.json](/Users/himanshup/gsoc_kubeflow/docs-agent/validation/results/run_20260320_202538.json)

At that point:

- `Precision@3 = 100%`

That result is for the current Phase 1 golden dataset, not the broader 150-question Phase 2 benchmark.

---

## 12. Phase 2 Deep Dive

Phase 2 builds the core agent layer on top of the Phase 1 retrieval base.

### 12.1 Router

File:

- [router.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/core/router.py)

Role:

- classify the query into `docs`, `code`, or `hybrid`

How it works:

- uses Groq if available
- low temperature classification prompt
- heuristic fallback if Groq is unavailable

Why this matters:

- conceptual questions should prefer docs
- manifest/config questions should prefer code
- mixed questions should hit both collections

### 12.2 Docs search tool

File:

- [search_docs_tool.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/tools/search_docs_tool.py)

Role:

- query `docs_collection`

What it returns:

- chunk text
- source URL
- page title
- heading
- section
- score

### 12.3 Code search tool

File:

- [search_code_tool.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/tools/search_code_tool.py)

Role:

- query `code_collection`

What it returns:

- chunk text
- file path
- language
- extension
- symbol name
- folder context
- line range
- commit SHA
- GitHub URL citation
- score

It also supports optional `file_type` filtering:

- `yaml`
- `md`
- `py`
- `go`

### 12.4 MCP server

File:

- [mcp_server.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/tools/mcp_server.py)

Role:

- expose the two retrieval tools via MCP

Supported transports:

- `stdio`
- `streamable-http`

Exposed tools:

- `search_kubeflow_docs`
- `search_kubeflow_code`

### 12.5 Main RAG agent

File:

- [rag_agent.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/core/rag_agent.py)

Role:

- orchestrate the full question-answer flow

Flow:

1. classify intent
2. search docs and/or code
3. combine hits
4. build a bounded context window
5. call Groq if available
6. return structured answer and citations
7. degrade gracefully if Groq or Milvus is unavailable

Important behavior:

- context token budget defaults to `3000`
- generation retries with backoff
- supports streaming token output
- uses fallback token counting if `tiktoken` is unavailable

### 12.6 API server

File:

- [server.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/core/server.py)

Endpoints:

- `POST /query`
- `GET /health`
- `WebSocket /ws/query`

`POST /query`:

- synchronous request/response

`GET /health`:

- checks Milvus
- checks Groq API availability if `GROQ_API_KEY` is set

`WebSocket /ws/query`:

- streams:
  - `thinking`
  - `searching`
  - `chunk`
  - `done`

### 12.7 kagent manifests

Files:

- [model-config.yaml](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/kagent/model-config.yaml)
- [mcp-tool-docs.yaml](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/kagent/mcp-tool-docs.yaml)
- [mcp-tool-code.yaml](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/kagent/mcp-tool-code.yaml)
- [agent-crd.yaml](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/kagent/agent-crd.yaml)

Role:

- provide Kubernetes-native deployment resources for kagent

### 12.8 KServe manifest

File:

- [inference-service.yaml](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/kserve/inference-service.yaml)

Role:

- deploy the Phase 2 API server through KServe as a custom predictor container

---

## 13. Role of Groq

Groq is the Phase 2 LLM provider.

It is used for:

- intent routing classification
- final grounded answer generation

It is not used for:

- embeddings
- chunking
- vector storage
- crawling

If Groq is not configured:

- routing falls back to heuristics
- answer generation falls back to returning grounded snippets directly

---

## 14. Environment Variables

### 14.1 Phase 1 variables

- `MILVUS_HOST`
- `MILVUS_PORT`
- `MILVUS_TOKEN`
- `MILVUS_DROP_EXISTING`
- `EMBEDDING_MODEL`
- `OPENAI_API_KEY`
- `KUBEFLOW_MANIFESTS_REPO`
- `KUBEFLOW_DOCS_URL`
- `CHUNK_SIZE_TOKENS`
- `CHUNK_OVERLAP_TOKENS`
- `CRAWL_DELAY_SECONDS`

### 14.2 Phase 2 variables

- `GROQ_API_KEY`
- `GROQ_BASE_URL`
- `GROQ_TIMEOUT_SECONDS`
- `LLM_MODEL`
- `LLM_TEMPERATURE`
- `MAX_CONTEXT_TOKENS`
- `MCP_TRANSPORT`
- `MCP_SERVER_PORT`
- `API_SERVER_PORT`
- `LOG_LEVEL`

Default LLM model:

- `llama-3.1-8b-instant`

Default temperature:

- `0.1`

---

## 15. Python Dependencies

### 15.1 Phase 1

File:

- [phase1_requirements.txt](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/phase1_requirements.txt)

Main packages:

- `kfp`
- `pymilvus`
- `sentence-transformers`
- `tiktoken`
- `beautifulsoup4`
- `requests`
- `gitpython`
- `PyYAML`
- `openai`
- `python-dotenv`
- `torch`

### 15.2 Phase 2

File:

- [agent/requirements.txt](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/requirements.txt)

Main packages:

- `fastapi`
- `uvicorn`
- `websockets`
- `groq`
- `mcp`
- `fastmcp`
- `sentence-transformers`
- `pymilvus`
- `ragas`
- `langchain-core`
- `langchain-community`
- `langchain-openai`
- `python-dotenv`
- `httpx`
- `tiktoken`
- `datasets`
- `pandas`

Important note:

The original older FastAPI/MCP pin combination had dependency conflicts, so the current `agent/requirements.txt` reflects the compatible versions that were verified locally.

---

## 16. How To Install

### 16.1 Recommended local environment

Recommended:

- Python `3.11`

Reason:

- Phase 2 runtime and evaluation dependencies are more reliable there
- the Docker image for Phase 2 also uses Python `3.11`

### 16.2 Install Phase 1

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
./venv/bin/pip install -r pipelines/phase1_requirements.txt
```

### 16.3 Install Phase 2

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
./venv/bin/pip install -r agent/requirements.txt
```

### 16.4 Start Milvus

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent/backend
docker compose up -d
docker compose ps
```

---

## 17. How To Run Phase 1

### 17.1 Docs ingestion

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
./venv/bin/python -m pipelines.docs_ingestion.pipeline --local
```

### 17.2 Code ingestion

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
./venv/bin/python -m pipelines.code_ingestion.pipeline --local
```

### 17.3 Compile KFP YAML

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
./venv/bin/python pipelines/docs_ingestion/pipeline.py
./venv/bin/python pipelines/code_ingestion/pipeline.py
```

Outputs:

- [docs pipeline YAML](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/docs_ingestion/pipeline.yaml)
- [code pipeline YAML](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/code_ingestion/pipeline.yaml)
- [full pipeline YAML](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/code_ingestion/full_pipeline.yaml)

### 17.4 Validate retrieval

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
./venv/bin/python validation/golden_dataset_validator.py
```

---

## 18. How To Run Phase 2

### 18.1 Run the API server

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
export MILVUS_HOST=localhost
export MILVUS_PORT=19530
export GROQ_API_KEY=<your-groq-key>
./venv/bin/python -m agent.core.server
```

### 18.2 Run the MCP server

HTTP mode:

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
export MILVUS_HOST=localhost
export MILVUS_PORT=19530
./venv/bin/python -m agent.tools.mcp_server
```

stdio mode:

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
MCP_TRANSPORT=stdio ./venv/bin/python -m agent.tools.mcp_server
```

### 18.3 Run the benchmark runner

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
./venv/bin/python agent/tests/run_benchmark.py --limit 10
```

### 18.4 Run RAGAS

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
export GROQ_API_KEY=<your-groq-key>
./venv/bin/python agent/tests/ragas_eval.py --limit 20
```

---

## 19. How To Use It

### 19.1 Query through REST

```bash
curl -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{"question":"What is Katib in Kubeflow?"}'
```

### 19.2 Query through WebSocket

Use any WebSocket client and send:

```json
{"question":"What is Katib in Kubeflow?"}
```

Expected streamed event types:

- `thinking`
- `searching`
- `chunk`
- `done`

### 19.3 Query through MCP

Start the MCP server and connect it from an MCP-capable client using either:

- stdio transport
- streamable HTTP transport

---

## 20. How To Verify That It Is Functional

### 20.1 Basic infrastructure check

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent/backend
docker compose ps
```

You should see healthy Milvus-related containers.

### 20.2 Health endpoint check

```bash
curl http://localhost:8080/health
```

Expected:

- Milvus should be healthy if containers are up
- Groq should be healthy only if `GROQ_API_KEY` is configured

### 20.3 REST query check

Ask:

- `What is Katib in Kubeflow?`

Expected:

- response intent should usually be `docs`
- sources should be returned
- if no Groq key is set, grounded fallback snippets should still be returned

### 20.4 MCP import/startup check

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
./venv/bin/python -m agent.tools.mcp_server
```

If it starts without import errors, the MCP server path is healthy.

### 20.5 Benchmark parser check

The benchmark runner should parse all 150 questions from:

- [KUBEFLOW_BENCHMARK_FULL_DATASET.md](/Users/himanshup/gsoc_kubeflow/docs-agent/validation-dataset/KUBEFLOW_BENCHMARK_FULL_DATASET.md)

### 20.6 Benchmark smoke output

The current smoke output is saved at:

- [benchmark_smoke.json](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/tests/results/benchmark_smoke.json)

---

## 21. What Has Been Confirmed Already

At the current repo state, the following have been confirmed:

- Phase 1 retrieval foundation exists and works
- Milvus local stack works
- docs and code collections exist
- strict Phase 1 golden validation has reached 100% on the current golden set
- all new Phase 2 Python files compile
- FastAPI server imports correctly
- FastMCP server imports correctly
- degraded query path works against live Milvus
- `POST /query` works through `TestClient`
- benchmark parser works
- benchmark smoke run writes output

---

## 22. What Has Not Been Fully Confirmed Yet

These items still need live confirmation:

- Groq-backed final generation with a real `GROQ_API_KEY`
- streamed WebSocket behavior against a live running server
- full RAGAS execution in a clean Python 3.11 environment
- real kagent deployment on a cluster
- full KServe deployment and runtime validation

Also important:

The 150-question benchmark contains many repo-internal questions that are not fully covered by the current indexed Phase 1 corpora. That means:

- the benchmark harness works
- the current full benchmark score will not be meaningful until you either:
  - add repo-source retrieval for this repository itself
  - or narrow the benchmark slice to the current indexed sources

---

## 23. Current Known Limitations

1. The current RAG agent searches the Phase 1 corpora, not the entire project repo.
2. No persistent conversation state exists yet.
3. No authentication middleware is wired into the FastAPI server yet.
4. Full tracing/telemetry is not implemented yet.
5. kagent manifests are prepared, but not cluster-validated in this local verification pass.
6. Some heavier evaluation dependencies are easiest to run in Python 3.11 rather than the shared Python 3.13 desktop venv.

---

## 24. What More Can Be Done Next

Here are the most valuable next improvements.

### 24.1 Short-term improvements

- add repo-source retrieval for this repo so the 150-question benchmark becomes truly relevant
- run live Groq-backed end-to-end tests and record latency
- add CI checks for imports, server startup, and benchmark smoke tests
- add authentication and rate limiting
- add OpenTelemetry tracing

### 24.2 Retrieval improvements

- add reranking beyond the current lightweight hybrid strategy
- add richer metadata filters
- add more benchmark slices for docs-only, code-only, and hybrid questions

### 24.3 Agent improvements

- add conversation memory/state store
- add richer hybrid planning
- add more tools beyond docs/code search
- add guardrails and safety checks

### 24.4 Deployment improvements

- validate kagent manifests on a real cluster
- validate KServe deployment end to end
- add Helm packaging for the Phase 2 services

---

## 25. Best Reading Order If You Want To Understand Everything

If you want to study the code in a good order, read it like this:

1. [PROJECT_STATUS_AND_RUNBOOK.md](/Users/himanshup/gsoc_kubeflow/docs-agent/PROJECT_STATUS_AND_RUNBOOK.md)
2. [pipelines/PHASE1_README.md](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/PHASE1_README.md)
3. [backend/schemas/docs_collection_schema.py](/Users/himanshup/gsoc_kubeflow/docs-agent/backend/schemas/docs_collection_schema.py)
4. [backend/schemas/code_collection_schema.py](/Users/himanshup/gsoc_kubeflow/docs-agent/backend/schemas/code_collection_schema.py)
5. [pipelines/shared/embedding_utils.py](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/shared/embedding_utils.py)
6. [pipelines/shared/milvus_utils.py](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/shared/milvus_utils.py)
7. [pipelines/shared/retrieval_strategy.py](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/shared/retrieval_strategy.py)
8. [agent/RESEARCH.md](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/RESEARCH.md)
9. [agent/core/router.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/core/router.py)
10. [agent/tools/search_docs_tool.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/tools/search_docs_tool.py)
11. [agent/tools/search_code_tool.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/tools/search_code_tool.py)
12. [agent/core/rag_agent.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/core/rag_agent.py)
13. [agent/core/server.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/core/server.py)
14. [agent/tools/mcp_server.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/tools/mcp_server.py)
15. [agent/tests/run_benchmark.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/tests/run_benchmark.py)
16. [agent/tests/ragas_eval.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/tests/ragas_eval.py)

---

## 26. Final Summary

What the project is right now:

- Phase 1 is a working ingestion and retrieval foundation.
- Phase 2 is a working agent skeleton with retrieval, routing, API, and MCP exposure.

What it is not yet:

- a fully cluster-validated, fully benchmarked, fully production-grade Kubeflow agent service

What makes it valuable already:

- the foundations are real
- the file structure is now meaningful
- the retrieval layer is strong
- the agent layer is no longer just an idea

If you study this file together with the linked source files, you will understand almost every important moving part in the current project.
