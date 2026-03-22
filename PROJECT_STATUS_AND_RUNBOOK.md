# Project Status And Runbook

This file explains what has already been built in `docs-agent`, what Phase 1 and Phase 2 currently cover, and how to run the project end to end.

## What Is Done

The project now has two implemented layers:

1. Phase 1 ingestion and retrieval foundation
2. Phase 2 agent, routing, and API foundation

Phase 1 is implemented around four working areas:

1. Documentation ingestion
   - Crawls `kubeflow.org` from `sitemap.xml`
   - Extracts article content and preserves heading structure
   - Chunks documentation into retrieval-friendly sections
   - Embeds chunks and stores them in Milvus `docs_collection`

2. Code and manifests ingestion
   - Clones `kubeflow/manifests`
   - Parses YAML, Markdown, Python, and Go inputs
   - Builds code-aware chunks with file and symbol context
   - Embeds chunks and stores them in Milvus `code_collection`

3. Vector storage and retrieval
   - Milvus standalone deployment for local and Kubernetes-based development
   - Separate schemas for docs and code collections
   - HNSW + COSINE indexing for semantic search

4. Retrieval validation
   - Golden dataset validator for benchmark-style evaluation
   - Cross-collection search support for docs and code questions
   - Precision measurement with configurable `top-k`

Phase 2 is implemented around five working areas:

5. Intent routing
   - LLM-first router for `docs`, `code`, and `hybrid`
   - Safe heuristic fallback when the LLM router is unavailable

6. Queryable RAG agent
   - Parallel retrieval for hybrid questions
   - Context assembly with token-budget trimming
   - Grounded answer generation with graceful degradation

7. MCP tool server
   - FastMCP server exposing `search_kubeflow_docs`
   - FastMCP server exposing `search_kubeflow_code`
   - HTTP and stdio transport support

8. API server
   - `POST /query` for synchronous queries
   - `WebSocket /ws/query` for streamed thinking/searching/chunk/done events
   - `GET /health` for Milvus and Groq checks

9. Evaluation and deployment scaffolding
   - 150-question benchmark runner
   - RAGAS evaluation harness
   - Kagent CRDs and KServe InferenceService manifests

## Main Files

- [pipelines/docs_ingestion/pipeline.py](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/docs_ingestion/pipeline.py): compiled KFP docs ingestion pipeline
- [pipelines/code_ingestion/pipeline.py](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/code_ingestion/pipeline.py): compiled KFP code ingestion pipeline and parent pipeline
- [pipelines/shared/embedding_utils.py](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/shared/embedding_utils.py): shared embedding client
- [pipelines/shared/milvus_utils.py](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/shared/milvus_utils.py): Milvus connection and search helpers
- [backend/schemas/docs_collection_schema.py](/Users/himanshup/gsoc_kubeflow/docs-agent/backend/schemas/docs_collection_schema.py): docs collection schema
- [backend/schemas/code_collection_schema.py](/Users/himanshup/gsoc_kubeflow/docs-agent/backend/schemas/code_collection_schema.py): code collection schema
- [backend/docker-compose.yaml](/Users/himanshup/gsoc_kubeflow/docs-agent/backend/docker-compose.yaml): local Milvus stack
- [backend/manifests/milvus-standalone.yaml](/Users/himanshup/gsoc_kubeflow/docs-agent/backend/manifests/milvus-standalone.yaml): Kubernetes Milvus deployment
- [validation/golden_dataset_validator.py](/Users/himanshup/gsoc_kubeflow/docs-agent/validation/golden_dataset_validator.py): retrieval benchmark
- [agent/core/router.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/core/router.py): intent classification
- [agent/core/rag_agent.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/core/rag_agent.py): main Phase 2 orchestration flow
- [agent/core/server.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/core/server.py): FastAPI REST + WebSocket server
- [agent/tools/mcp_server.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/tools/mcp_server.py): FastMCP server
- [agent/tools/search_docs_tool.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/tools/search_docs_tool.py): docs retrieval tool
- [agent/tools/search_code_tool.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/tools/search_code_tool.py): code retrieval tool
- [agent/tests/run_benchmark.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/tests/run_benchmark.py): 150-question benchmark runner
- [agent/tests/ragas_eval.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/tests/ragas_eval.py): RAGAS evaluation script
- [agent/kagent/agent-crd.yaml](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/kagent/agent-crd.yaml): kagent agent definition
- [agent/kserve/inference-service.yaml](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/kserve/inference-service.yaml): KServe deployment manifest

## What Was Improved For Production-Readier Operation

- Local loaders no longer drop collections by default on rerun.
- The compiled docs KFP path now preserves HTML headings before chunking.
- The docs KFP chunking path now aligns more closely with the improved local chunker.
- The validator defaults back to `Precision@3`, which is the stricter benchmark.
- The code pipeline can now compile its own pipeline YAML and the composed full-ingestion YAML.
- YAML/manifests now carry Kubernetes-aware retrieval context, including path hints, domain hints, and kustomize/resource summaries.
- Hybrid reranking now helps manifest-heavy queries prefer the right YAML/code hits over broad prose pages.

## Current Benchmark Snapshot

Based on the latest strict validation run:

- `Precision@3`: `100.00%`
- Docs precision: `100.00%`
- YAML/code precision: `100.00%`
- Docs collection size: `2184` entities
- Code collection size: `1765` entities

Latest saved validation report:

- [validation/results/run_20260320_202538.json](/Users/himanshup/gsoc_kubeflow/docs-agent/validation/results/run_20260320_202538.json)

## Phase 2 Current Status

Phase 2 code is now scaffolded and locally verified at the following levels:

- All new `agent/*.py` files compile successfully.
- The FastAPI server imports successfully in the repo venv.
- The FastMCP server imports successfully in the repo venv.
- The RAG agent can answer questions through the degraded path when `GROQ_API_KEY` is absent.
- A benchmark smoke test runs and writes output:
  - [agent/tests/results/benchmark_smoke.json](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/tests/results/benchmark_smoke.json)

Current local limitation:

- `GROQ_API_KEY` was not configured in the shell used for verification, so live Groq answer generation and RAGAS scoring were not executed yet.

## How To Run Locally

### 1. Install dependencies

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
./venv/bin/pip install -r pipelines/phase1_requirements.txt
./venv/bin/pip install -r agent/requirements.txt
```

Recommended for full Phase 2 compatibility:

- Use Python `3.11` for the agent image and fresh local environments.
- The shared desktop venv in this repo is Python `3.13`, which is fine for core runtime checks but slower for some heavier eval dependencies.

### 2. Start Milvus

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent/backend
docker compose up -d
docker compose ps
```

### 3. Run docs ingestion locally

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
./venv/bin/python -m pipelines.docs_ingestion.pipeline --local
```

For a faster smoke test:

```bash
./venv/bin/python -m pipelines.docs_ingestion.pipeline --local --max_pages 10
```

### 4. Run code ingestion locally

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
./venv/bin/python -m pipelines.code_ingestion.pipeline --local
```

### 5. Run validation

Use the stricter benchmark first:

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
./venv/bin/python validation/golden_dataset_validator.py
```

Optional looser benchmark for comparison:

```bash
./venv/bin/python validation/golden_dataset_validator.py --top-k 5
```

### 6. Compile KFP pipeline YAML

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
./venv/bin/python pipelines/docs_ingestion/pipeline.py
./venv/bin/python pipelines/code_ingestion/pipeline.py
```

Generated files:

- [pipelines/docs_ingestion/pipeline.yaml](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/docs_ingestion/pipeline.yaml)
- [pipelines/code_ingestion/pipeline.yaml](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/code_ingestion/pipeline.yaml)
- [pipelines/code_ingestion/full_pipeline.yaml](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/code_ingestion/full_pipeline.yaml)

### 7. Run the Phase 2 API server

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
export MILVUS_HOST=localhost
export MILVUS_PORT=19530
export GROQ_API_KEY=<your-groq-key>
./venv/bin/python -m agent.core.server
```

Available endpoints:

- `POST /query`
- `GET /health`
- `WebSocket /ws/query`

Example request:

```bash
curl -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{"question":"What is Katib in Kubeflow?"}'
```

### 8. Run the Phase 2 MCP server

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
export MILVUS_HOST=localhost
export MILVUS_PORT=19530
./venv/bin/python -m agent.tools.mcp_server
```

For stdio mode:

```bash
MCP_TRANSPORT=stdio ./venv/bin/python -m agent.tools.mcp_server
```

### 9. Run the Phase 2 benchmark runner

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
./venv/bin/python agent/tests/run_benchmark.py --limit 10
```

### 10. Run the RAGAS evaluation

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
export GROQ_API_KEY=<your-groq-key>
./venv/bin/python agent/tests/ragas_eval.py --limit 20
```

## Important Environment Variables

- `MILVUS_HOST`: defaults to `localhost`
- `MILVUS_PORT`: defaults to `19530`
- `MILVUS_TOKEN`: empty by default for local development
- `MILVUS_DROP_EXISTING`: defaults to `false`; set to `true` only when you intentionally want to recreate a collection
- `EMBEDDING_MODEL`: defaults to `sentence-transformers/all-MiniLM-L6-v2`
- `OPENAI_API_KEY`: required only if you switch to an OpenAI embedding model
- `KUBEFLOW_MANIFESTS_REPO`: defaults to `https://github.com/kubeflow/manifests`
- `KUBEFLOW_DOCS_URL`: defaults to `https://www.kubeflow.org`
- `CHUNK_SIZE_TOKENS`: defaults to `500`
- `CHUNK_OVERLAP_TOKENS`: defaults to `50`
- `CRAWL_DELAY_SECONDS`: defaults to `1`
- `GROQ_API_KEY`: required for live Phase 2 generation and evaluation
- `MCP_TRANSPORT`: defaults to `http`; set to `stdio` for local MCP clients
- `MCP_SERVER_PORT`: defaults to `8083`
- `API_SERVER_PORT`: defaults to `8080`
- `MAX_CONTEXT_TOKENS`: defaults to `3000`
- `LLM_MODEL`: defaults to `llama-3.1-8b-instant`
- `LLM_TEMPERATURE`: defaults to `0.1`

## Suggested Mentor-Facing Positioning

Use this wording when presenting the project:

- Phase 1 ingestion and retrieval foundation is implemented and benchmarked.
- Phase 2 core agent scaffolding is implemented with routing, dual-collection retrieval tools, FastAPI endpoints, MCP exposure, and deployment manifests.
- The repo now supports safe local reruns, KFP pipeline compilation, Milvus-backed validation, and a clear path to kagent deployment.
- Live Groq-backed generation should be demonstrated with a configured API key before calling the Phase 2 stack fully production-ready.

## What Still Needs Work Before Calling It Fully Production-Grade

- Run live Groq-backed end-to-end API tests and capture latency numbers.
- Add CI for `agent/` imports, MCP startup, and benchmark smoke tests.
- Install and verify the full RAGAS stack in a clean Python 3.11 environment or CI image.
- Add authentication, tracing, and persistent session state before calling the Phase 2 service fully production-grade.

## Recommended Next Work

1. Raise YAML/code retrieval quality with richer manifest metadata and reranking.
2. Expand the validator to 40-50 questions and treat `Precision@3` as the primary metric.
3. Add a recurring-run helper or automation for KFP schedules.
4. Begin Phase 2 only after the Phase 1 benchmark is stable and reproducible.
