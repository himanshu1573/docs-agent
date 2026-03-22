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
