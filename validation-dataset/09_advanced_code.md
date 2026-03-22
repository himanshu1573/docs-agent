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
