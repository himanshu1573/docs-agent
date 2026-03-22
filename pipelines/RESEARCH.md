# Phase 1 Research — Agentic RAG on Kubeflow

Research findings compiled during the planning phase for the GSoC 2026 Agentic RAG project.

---

## 1. kubeflow.org Site Structure — Findings from Sitemap Analysis

**Source:** [kubeflow.org/sitemap.xml](https://www.kubeflow.org/sitemap.xml)

- **~130 crawlable documentation URLs** across the site
- **No `robots.txt` restrictions** — `User-agent: *` with no `Disallow` rules
- Built with **Hugo** (Go-based SSG) + **Docsy theme**
- Raw Markdown source at: [github.com/kubeflow/website](https://github.com/kubeflow/website) → `content/en/`

### Key Sections
| Section Path | Content Area | Approx. Pages |
|---|---|---|
| `docs/started/` | Installation, architecture, intro | ~8 |
| `docs/components/pipelines/` | KFP concepts, SDK, user guides | ~40 |
| `docs/components/kserve/` | Model serving/inference | ~5 |
| `docs/components/katib/` | Hyperparameter tuning | ~15 |
| `docs/components/trainer/` | Distributed training | ~25 |
| `docs/components/notebooks/` | Interactive dev environments | ~8 |
| `docs/components/model-registry/` | Model lifecycle management | ~6 |
| `docs/components/spark-operator/` | Spark on Kubernetes | ~12 |
| `docs/components/central-dash/` | Central Dashboard | ~5 |
| `docs/genai/` | GenAI use cases | ~3 |
| `docs/about/` | Community, governance | ~5 |
| `docs/kubeflow-platform/` | Releases, distributions | ~15 |

### Sitemap Bug
All URLs in the sitemap are **duplicated** with a double prefix:
```
https://www.kubeflow.orghttps://www.kubeflow.org/docs/...
```
The crawler strips this prefix to get the correct URL.

---

## 2. kubeflow/manifests Repo — Folder Breakdown and File Type Counts

**Source:** [github.com/kubeflow/manifests](https://github.com/kubeflow/manifests) (~1,371 commits)

### Directory Structure
| Directory | Purpose | Primary File Types |
|---|---|---|
| `applications/` | Kubeflow component manifests (KFP, Katib, etc.) | YAML (kustomize) |
| `common/` | Shared infra (Istio, Dex, cert-manager, KNative) | YAML (kustomize) |
| `experimental/` | Experimental features + Helm charts | YAML, Python |
| `example/` | Example configurations | YAML |
| `proposals/` | Design proposals | Markdown |
| `releases/` | Release-specific overlays | YAML |
| `scripts/` | CI/CD and utility scripts | Shell, Python |
| `tests/` | Test configurations and scripts | YAML, Shell, Python |

### Dominant File Types
- **YAML** (~80%): kustomize bases, overlays, patches, and raw K8s manifests
- **Shell** (~10%): Deployment and test scripts
- **Python** (~5%): Test utilities and experimental code
- **Go** (~2%): Minimal — mostly in older components
- **Markdown** (~3%): READMEs, proposals, documentation

All components are deployable with **kustomize**. Experimental Helm charts available under `experimental/helm/`.

---

## 3. Chunking Strategy Decision — Why Heading-Based for Docs, AST for Code

### Documentation (Markdown)
- **Strategy:** H2/H3 heading-based splitting
- **Rationale:** Each heading demarcates a semantically coherent topic section. Preserving these boundaries keeps the context meaningful for retrieval
- **Token limits:** 100–500 tokens per chunk, 50 token overlap
- **Fallback:** Recursive character splitting for sections exceeding 500 tokens

### Code Files
| File Type | Strategy | Rationale |
|---|---|---|
| Python (`.py`) | `ast` module — extract functions/classes | Captures logical code units with docstrings and signatures |
| Go (`.go`) | Regex on `func ` / `type ... struct` | No Go AST parser available in Python; regex accurately identifies function and struct boundaries |
| YAML (`.yaml`) | Split by `kind` field (multi-doc `---`) | Each K8s resource (Deployment, Service, ConfigMap) is a self-contained deployable unit |
| Markdown (`.md`) | H2/H3 heading split (same as docs) | Consistent approach for README and proposal documents |

### Token Limits for Code
- **Range:** 50–512 tokens
- **Context header** prepended: `# File: ... | Symbol: ... | Lang: ...`
- This header ensures the embedding captures both code semantics AND file location/structure

### Why Not Semantic Splitting?
Semantic splitting (using an LLM to determine optimal split points) was considered but rejected for Phase 1 because:
1. Adds API cost and latency to the ingestion pipeline
2. Heading-based and AST-based splitting already provides strong semantic boundaries
3. Simpler to debug and validate

---

## 4. Embedding Model Decision — Why all-MiniLM-L6-v2 for Phase 1

### Comparison
| Model | Dimensions | Cost | Speed | Prose Quality | Code Quality | Local |
|---|---|---|---|---|---|---|
| `all-MiniLM-L6-v2` | 384 | Free | Fast | Good | Adequate | ✅ |
| `all-mpnet-base-v2` | 768 | Free | Medium | Better | Adequate | ✅ |
| `nomic-embed-text` | 768 | Free | Medium | Good | **Best** | ✅ (Ollama) |
| `text-embedding-3-small` | 1536 | $0.02/1M | API | Good | Good | ❌ |

### Phase 1 Choice: `all-MiniLM-L6-v2`
- **Zero cost** — critical for development/testing phase
- **Fast** — < 30ms per batch on CPU; enables rapid iteration
- **384 dimensions** — smaller vectors = faster search, less storage
- **Adequate quality** — sufficient for validating the pipeline architecture

### Production Upgrade Path
- **`nomic-embed-text`** (Nomic Embed Code variant) for code-heavy collections — explicitly optimized for code semantics
- **`text-embedding-3-small`** as API fallback for OCI production deployment
- Model is fully **configurable via `EMBEDDING_MODEL` env var** — swap without code changes

---

## 5. Milvus Schema Decisions — Why HNSW, Why COSINE, Why These Fields

### Index Type: HNSW
- **Better query latency** than IVF_FLAT for datasets under 10M vectors
- **No training step** required (IVF requires a separate training phase)
- Parameters: `M=16` (graph connectivity), `efConstruction=200` (build quality)
- Trade-off: Higher memory usage (~2x vs IVF) but acceptable for Phase 1 scale

### Distance Metric: COSINE
- Standard for **normalized text embeddings** (sentence-transformers outputs are L2-normalized)
- Cosine similarity naturally handles varying text lengths
- Range [0, 1] is intuitive for ranking results

### Two Isolated Collections
Separate collections prevent semantic interference between documentation prose and code syntax:

**`docs_collection`** (10 fields): chunk_id, source_url, page_title, heading, section, chunk_text, token_count, chunk_index, crawled_at, embedding

**`code_collection`** (11 fields): chunk_id, file_path, extension, language, symbol_name, folder_context, chunk_text, start_line, end_line, commit_sha, embedding

### Why VARCHAR for Primary Key?
Using `chunk_id` (SHA256 hash) as VARCHAR PK enables **deterministic upsert** — re-running the pipeline won't create duplicates because the same content produces the same hash.

---

## 6. KFP v2 Design Decisions — Component vs Pipeline Boundaries

### Component Design
- Each pipeline step is a `@dsl.component` with `base_image='python:3.11-slim'`
- Dependencies are installed per-component via `packages_to_install`
- Data passes between steps using `Output[Dataset]` / `Input[Dataset]` (JSONL files)
- Each component is **independently testable** outside KFP using standalone functions

### Pipeline Composition
- Two independent pipelines: `docs_ingestion_pipeline` and `code_ingestion_pipeline`
- A parent `full_ingestion_pipeline` composes both to run in parallel
- All components currently have: `retry(3)`, `backoff('30s')`
- Timeout enforcement should be handled at the orchestration/runtime level in the current KFP v2.7 SDK environment

### Local Execution
Each pipeline supports `--local` mode for testing without a KFP cluster:
```bash
python pipelines/docs_ingestion/pipeline.py --local   # Runs locally
python pipelines/code_ingestion/pipeline.py --local   # Runs locally
python pipelines/docs_ingestion/pipeline.py           # Compiles to YAML
```

---

## 7. Known Limitations and Phase 2 Handoff Points

### Current Limitations
1. **No incremental indexing** — full re-crawl/re-clone on each pipeline run
2. **No webhook/signature verification** — Phase 1 doesn't validate source repo integrity per OWASP spec
3. **No guardrails** — output sanitization and Llama-Guard integration deferred to Phase 2
4. **Single embedding model** — no hybrid/reranking approach yet
5. **No auth on Milvus** — standalone dev mode has no token-based access control

### Phase 2 Handoff Points
- **Agent Router:** Build the semantic intent detection layer on top of these collections
- **MCP Tools:** Implement Model Context Protocol tools that query the collections
- **Incremental Updates:** Add change detection so only modified pages/files get re-embedded
- **Evaluation:** Expand golden dataset and integrate RAGAS for continuous evaluation
- **Production Deployment:** Switch to nomic-embed-text, add Milvus auth, deploy on OCI cluster
