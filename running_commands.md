# Running Commands

Here is the exact sequence of commands to run during your live demo. 

**Prerequisites:** 
- Make sure you are in the project root directory: `cd /Users/himanshup/gsoc_kubeflow/docs-agent`
- Make sure to stop any running API or MCP servers before starting.

---

### Step 1: Verify Milvus Infrastructure is Running
```bash
cd backend
docker compose ps
```
*(If it is not running, run `docker compose up -d`)*

### Step 2: Show the Ingested Data Chunk Counts
```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
./venv/bin/python -c "from pymilvus import connections, Collection; connections.connect('default', host='localhost', port='19530'); print(f'\nDocs Chunks: {Collection(\"docs_collection\").num_entities}\nCode Chunks: {Collection(\"code_collection\").num_entities}\n')"
```

### Step 3: Run the Golden Dataset Retrieval Validator
```bash
./venv/bin/python validation/golden_dataset_validator.py
```


### Step 4: Start the Agent API Server
```bash
./venv/bin/python -m agent.core.server
```
*(Wait until you see `Uvicorn running on http://0.0.0.0:8080`. Leave this terminal open.)*

### Step 5: Perform a Live End-to-End Query
**Open a NEW terminal tab** and run:
```bash
curl -s -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is Katib?", "session_id": "demo"}'
```
*(Scroll up slightly to show the `"sources"` array with the citations)*

### Step 6: Start the MCP Server (The Path Forward)
Go back to the first terminal where the API server is running, press `Ctrl+C` to stop it, and then run:
```bash
export PYTHONPATH=$PYTHONPATH:.
./venv/bin/fastmcp run agent/tools/mcp_server.py --port 8083 --transport sse
```
*(Explain that this exposes the RAG tools standardly so native Kubernetes agents can use them)*
