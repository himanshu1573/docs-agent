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
