# Phase 1 — Ingestion & Foundation

> Kubeflow Docs-Agent: Agentic RAG on Kubeflow (GSoC 2026)

This directory contains the **Phase 1** implementation — the complete data ingestion and vector persistence layer for a Kubernetes-native multi-agent RAG system.

---

## Architecture Overview

```
kubeflow.org ─────┐                          ┌─── docs_collection (Milvus)
   (sitemap)      │    ┌──────────────────┐  │
                  ├───►│ Docs Ingestion   ├──┘
                  │    │ Pipeline (KFP)   │
                  │    └──────────────────┘
                  │
kubeflow/manifests┐    ┌──────────────────┐  ┌─── code_collection (Milvus)
   (git clone)    ├───►│ Code Ingestion   ├──┘
                  │    │ Pipeline (KFP)   │
                  │    └──────────────────┘
```

Two parallel KFP v2 pipelines ingest documentation and code into isolated Milvus collections with HNSW/COSINE vector indexes.

---

## Quick Start

### Prerequisites
- Python 3.11+
- Docker & Docker Compose (for local Milvus)
- Git

### 1. Install Dependencies
```bash
cd pipelines
pip install -r phase1_requirements.txt
```

### 2. Start Milvus (Local)
```bash
cd backend
docker-compose up -d

# Verify all containers are running
docker-compose ps

# Test connection
python -c "from pymilvus import connections; connections.connect('default', host='localhost', port='19530'); print('✅ Connected to Milvus')"
```

### 3. Run Pipelines Locally

**Docs Ingestion** (crawls kubeflow.org):
```bash
# Test with 10 pages
python -m pipelines.docs_ingestion.pipeline --local
```

**Code Ingestion** (clones kubeflow/manifests):
```bash
python -m pipelines.code_ingestion.pipeline --local
```

### 4. Compile KFP YAML (for Kubeflow Pipelines cluster)
```bash
python pipelines/docs_ingestion/pipeline.py
# Output: pipelines/docs_ingestion/pipeline.yaml

python pipelines/code_ingestion/pipeline.py
# Output:
#   pipelines/code_ingestion/pipeline.yaml
#   pipelines/code_ingestion/full_pipeline.yaml
```

### 5. Validate Retrieval Quality
```bash
python validation/golden_dataset_validator.py
# Output: validation/results/run_<timestamp>.json

# Optional: compare a looser retrieval target
python validation/golden_dataset_validator.py --top-k 5
```

---

## Directory Structure

```
pipelines/
├── docs_ingestion/              # Docs ingestion pipeline
│   ├── components/
│   │   ├── crawler.py           # Sitemap-based web crawler
│   │   ├── chunker.py           # H2/H3 heading-based text splitter
│   │   ├── embedder.py          # Embedding with configurable model
│   │   └── loader.py            # Milvus upsert with schema creation
│   └── pipeline.py              # KFP v2 pipeline definition
├── code_ingestion/              # Code ingestion pipeline
│   ├── components/
│   │   ├── repo_cloner.py       # Git clone + file collector
│   │   ├── ast_parser.py        # Multi-language code parser
│   │   ├── chunker.py           # Token-aware code chunker
│   │   ├── embedder.py          # Code embedding with context headers
│   │   └── loader.py            # Milvus upsert for code collection
│   └── pipeline.py              # KFP v2 pipeline + parent pipeline
├── shared/
│   ├── embedding_utils.py       # Unified embedding client
│   └── milvus_utils.py          # Milvus connection & operations
├── phase1_requirements.txt      # Python dependencies
└── RESEARCH.md                  # Research findings
backend/
├── schemas/
│   ├── docs_collection_schema.py
│   └── code_collection_schema.py
├── manifests/
│   └── milvus-standalone.yaml   # K8s deployment manifest
└── docker-compose.yaml          # Local dev stack
validation/
├── golden_dataset_validator.py  # Retrieval quality benchmark
├── golden_dataset.csv           # 20 test questions
└── results/                     # Timestamped validation runs
```

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `MILVUS_HOST` | `localhost` | Milvus server host |
| `MILVUS_PORT` | `19530` | Milvus server port |
| `MILVUS_TOKEN` | *(empty)* | Auth token (no auth for local) |
| `MILVUS_DROP_EXISTING` | `false` | Set to `true` only when you explicitly want to recreate a collection |
| `EMBEDDING_MODEL` | `sentence-transformers/all-MiniLM-L6-v2` | Embedding model |
| `OPENAI_API_KEY` | *(optional)* | Only if EMBEDDING_MODEL=openai |
| `KUBEFLOW_MANIFESTS_REPO` | `https://github.com/kubeflow/manifests` | Code repo URL |
| `KUBEFLOW_DOCS_URL` | `https://www.kubeflow.org` | Docs site URL |
| `CHUNK_SIZE_TOKENS` | `500` | Max tokens per doc chunk |
| `CHUNK_OVERLAP_TOKENS` | `50` | Overlap between doc chunks |
| `CRAWL_DELAY_SECONDS` | `1` | Delay between HTTP requests |

---

## Component Details

### Docs Ingestion Flow
1. **Crawler** → Parses `sitemap.xml`, fetches pages, strips nav/footer, extracts main content
2. **Chunker** → Splits by H2/H3 headings, 100-500 tokens, 50-token overlap
3. **Embedder** → Encodes chunks using `all-MiniLM-L6-v2` (384 dims)
4. **Loader** → Upserts into `docs_collection` via chunk_id primary key

### Code Ingestion Flow
1. **Repo Cloner** → Shallow-clones repo, records commit SHA, filters files by type/size
2. **AST Parser** → Python AST, Go regex, YAML kind-split, Markdown heading-split
3. **Chunker** → Enforces 50-512 token limits, prepends context headers
4. **Embedder** → Same model, includes context header in embedding input
5. **Loader** → Upserts into `code_collection` via chunk_id primary key

### Shared Utilities
- `embedding_utils.py` — Supports `sentence-transformers` (local) and `openai` (API) with batching + retry
- `milvus_utils.py` — Connection, collection creation, upsert, search with exponential backoff

### Production-Readier Fixes Applied
- Non-destructive local loads by default (`MILVUS_DROP_EXISTING=false`)
- Compiled docs pipeline now preserves headings before text extraction
- Docs KFP chunker now matches local chunking behavior more closely
- Code pipeline compilation now also exports `full_pipeline.yaml`
- Validator defaults back to `Precision@3` while still supporting `--top-k 5`
- Manifest/code retrieval now uses richer Kubernetes-aware chunk context plus hybrid reranking

---

## Success Criteria

- [x] Milvus running locally via docker-compose with both collections
- [x] Docs pipeline loads > 500 chunks into `docs_collection`
- [x] Code pipeline loads > 1000 chunks into `code_collection`
- [x] Golden dataset validator reports Precision@3 > 0.70
- [x] Both pipelines compile to valid KFP YAML
- [x] All env vars documented and working
