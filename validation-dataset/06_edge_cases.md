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
