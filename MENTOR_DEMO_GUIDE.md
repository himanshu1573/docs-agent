# Mentor Demo Guide

This guide is for showing the current `docs-agent` project to mentors in a clean, honest, and convincing way.

It focuses on:

- what to show first
- which commands to run
- which metrics to report
- how to explain those metrics
- what limitations to mention clearly

This guide is designed for a live demo or mentor review session.

---

## 1. Demo Goal

The goal of the demo is to prove three things:

1. Phase 1 retrieval and indexing are real and measurable.
2. Phase 2 agent scaffolding is implemented and functional.
3. The project has a clear path from retrieval foundation to full agentic Kubeflow deployment.

Do not try to oversell unfinished parts.

The strongest mentor-facing position is:

- Phase 1 is implemented and benchmarked.
- Phase 2 core agent infrastructure is implemented and locally runnable.
- Live Groq-backed generation and full cluster validation are the next step, not a hidden assumption.

---

## 2. What To Show First

Show the project in this order:

1. architecture summary
2. Phase 1 retrieval evidence
3. live local API query
4. MCP and kagent scaffolding
5. metrics
6. limitations and next steps

This sequence keeps the demo grounded.

---

## 3. Files To Keep Open During The Demo

Keep these files ready:

- [PROJECT_FULL_DEEP_DIVE.md](/Users/himanshup/gsoc_kubeflow/docs-agent/PROJECT_FULL_DEEP_DIVE.md)
- [PROJECT_STATUS_AND_RUNBOOK.md](/Users/himanshup/gsoc_kubeflow/docs-agent/PROJECT_STATUS_AND_RUNBOOK.md)
- [pipelines/PHASE1_README.md](/Users/himanshup/gsoc_kubeflow/docs-agent/pipelines/PHASE1_README.md)
- [agent/core/router.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/core/router.py)
- [agent/core/rag_agent.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/core/rag_agent.py)
- [agent/core/server.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/core/server.py)
- [agent/tools/mcp_server.py](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/tools/mcp_server.py)
- [agent/kagent/agent-crd.yaml](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/kagent/agent-crd.yaml)
- [validation/results/run_20260320_202538.json](/Users/himanshup/gsoc_kubeflow/docs-agent/validation/results/run_20260320_202538.json)

Optional:

- [agent/tests/results/benchmark_smoke.json](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/tests/results/benchmark_smoke.json)

---

## 4. Pre-Demo Checklist

Before the demo, make sure:

1. Milvus is running.
2. Both collections are populated.
3. You know whether `GROQ_API_KEY` is configured.
4. You know whether you are showing:
   - degraded fallback mode
   - or full Groq-backed generation mode

### 4.1 Infrastructure check

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent/backend
docker compose ps
```

Expected:

- `milvus-etcd` healthy
- `milvus-minio` healthy
- `milvus-standalone` healthy

### 4.2 Collection check

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
./venv/bin/python -c "from pymilvus import connections, Collection; connections.connect('default', host='localhost', port='19530'); print('docs', Collection('docs_collection').num_entities); print('code', Collection('code_collection').num_entities)"
```

Expected approximate current values:

- `docs_collection`: `2184`
- `code_collection`: `1765`

---

## 5. Suggested Demo Script

### Step 1. Explain the architecture in one minute

Suggested explanation:

"Phase 1 builds the retrieval foundation. It crawls Kubeflow docs and parses `kubeflow/manifests`, embeds both into isolated Milvus collections, and validates retrieval quality. Phase 2 builds the agent layer on top: a router classifies the query, retrieval tools search the right collection, and the API or MCP layer exposes that flow for users, IDEs, and kagent."

### Step 2. Show Phase 1 retrieval metric

Run:

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
./venv/bin/python validation/golden_dataset_validator.py
```

What to say:

- this is the strict retrieval validation
- it measures `Precision@3`
- it checks whether the expected source appears in the top 3 results

Main metric to report:

- `overall_precision_at_k`
- `precision_by_file_type`

Current strong reference result already saved:

- [run_20260320_202538.json](/Users/himanshup/gsoc_kubeflow/docs-agent/validation/results/run_20260320_202538.json)

Current reference values:

- `Precision@3 = 1.0`
- `md = 1.0`
- `yaml = 1.0`

### Step 3. Start the API server

If you have Groq:

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
export MILVUS_HOST=localhost
export MILVUS_PORT=19530
export GROQ_API_KEY=<your-groq-key>
./venv/bin/python -m agent.core.server
```

If you do not have Groq:

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
export MILVUS_HOST=localhost
export MILVUS_PORT=19530
./venv/bin/python -m agent.core.server
```

### Step 4. Hit the health endpoint

```bash
curl http://localhost:8080/health
```

What to say:

- if Groq is configured, both `milvus` and `groq` should be healthy
- if Groq is missing, the service is still functional in degraded retrieval mode

### Step 5. Run a live query

```bash
curl -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{"question":"What is Katib in Kubeflow?"}'
```

What to say:

- the router should usually classify this as `docs`
- the service should return sources
- with Groq enabled, you get a generated grounded answer
- without Groq, you still get grounded fallback snippets

### Step 6. Show the MCP surface

Run:

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
./venv/bin/python -m agent.tools.mcp_server
```

What to say:

- the same retrieval capabilities are exposed through MCP
- this is what makes IDE integration and kagent tool registration practical

### Step 7. Show kagent manifests

Open:

- [agent-crd.yaml](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/kagent/agent-crd.yaml)
- [model-config.yaml](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/kagent/model-config.yaml)
- [mcp-tool-docs.yaml](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/kagent/mcp-tool-docs.yaml)
- [mcp-tool-code.yaml](/Users/himanshup/gsoc_kubeflow/docs-agent/agent/kagent/mcp-tool-code.yaml)

What to say:

- Architecture B is the primary target
- the CRDs are prepared
- the MCP tools are ready to be referenced by kagent

---

## 6. Metrics To Run

These are the main metrics you should report.

### 6.1 Phase 1 retrieval quality

Command:

```bash
./venv/bin/python validation/golden_dataset_validator.py
```

Metric names:

- `overall_precision_at_k`
- `precision_by_file_type`
- `correct_retrievals`
- `total_questions`

How to explain:

- this is retrieval-only quality
- it says whether the right source is found
- it does not yet measure answer quality

### 6.2 Collection size metrics

Command:

```bash
./venv/bin/python -c "from pymilvus import connections, Collection; connections.connect('default', host='localhost', port='19530'); print({'docs': Collection('docs_collection').num_entities, 'code': Collection('code_collection').num_entities})"
```

Metric names:

- `docs_collection` entity count
- `code_collection` entity count

How to explain:

- these prove ingestion really happened
- they also help confirm reruns did not wipe data unexpectedly

### 6.3 API health metric

Command:

```bash
curl http://localhost:8080/health
```

Metric names:

- `checks.milvus`
- `checks.groq`
- `details.docs_entities`
- `details.code_entities`

How to explain:

- this is a runtime status metric, not a quality metric

### 6.4 Query latency metric

Command:

```bash
time curl -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{"question":"What is Katib in Kubeflow?"}' > /tmp/docs-agent-query.json
cat /tmp/docs-agent-query.json
```

Metric names inside response:

- `retrieval_metadata.retrieval_time_ms`
- `generation_metadata.latency_ms`
- `generation_metadata.tokens_used`
- `confidence`

How to explain:

- retrieval time is Milvus search plus local retrieval processing
- generation latency is the LLM step
- confidence is a coarse score from top retrieval hits, not a calibrated probability

### 6.5 Benchmark runner metric

Command:

```bash
./venv/bin/python agent/tests/run_benchmark.py --limit 10
```

Metric names:

- `average_assertion_recall`
- per-question `assertion_recall`

How to explain:

- this is a lightweight answer-quality proxy
- it checks whether expected assertions appear in the answer
- it is much weaker than RAGAS, but fast to run

Important caveat:

The current 150-question benchmark includes repo-internal questions that are not fully covered by the current indexed corpora. So do not present this as a final overall system score yet.

### 6.6 RAGAS metrics

Command:

```bash
export GROQ_API_KEY=<your-groq-key>
./venv/bin/python agent/tests/ragas_eval.py --limit 20
```

Metric names:

- `context_precision`
- `context_recall`
- `faithfulness`
- `answer_relevancy`
- `overall`

How to explain:

- `context_precision`: how relevant the retrieved context is
- `context_recall`: how much of the needed truth is covered by retrieved context
- `faithfulness`: how grounded the answer is in retrieved context
- `answer_relevancy`: how well the answer addresses the question

Use this carefully:

- only show RAGAS if Groq is configured
- only show it after you confirm the environment is stable

---

## 7. Best Metrics To Quote In A Mentor Meeting

If you want a short metrics slide or spoken summary, use this set:

### Phase 1

- docs chunks indexed: `2184`
- code chunks indexed: `1765`
- golden validation `Precision@3`: `100%`
- markdown retrieval precision: `100%`
- YAML retrieval precision: `100%`

### Phase 2

- API endpoint implemented: yes
- WebSocket endpoint implemented: yes
- MCP server implemented: yes
- kagent manifests implemented: yes
- degraded local query path verified: yes
- Groq-backed live generation verified: only if you run it with a real key before the meeting

---

## 8. Honest Caveats To Say Out Loud

You should say these clearly if asked.

### Caveat 1

Phase 1 metrics are strong, but they measure retrieval on the current golden dataset, not every possible Kubeflow question.

### Caveat 2

The wider 150-question benchmark currently includes repo-internal questions outside the two indexed Phase 1 corpora, so it is not yet a fair final score for the current agent.

### Caveat 3

If Groq is not configured, the agent still works in degraded grounded mode, but that is not the same as showing live answer generation.

### Caveat 4

kagent and KServe manifests are implemented, but local code verification is not the same as full cluster rollout validation.

These caveats make your presentation stronger, not weaker.

---

## 9. Likely Mentor Questions And Good Answers

### Q: Why two Milvus collections?

Answer:

"Because docs and manifests behave differently semantically. Splitting them lets the router choose the right corpus and prevents noisy cross-contamination."

### Q: Why Groq?

Answer:

"Groq is used only for reasoning and answer generation, not embeddings or storage. It gives us a fast OpenAI-compatible inference path without needing our own GPU during development."

### Q: What is the biggest remaining gap?

Answer:

"The biggest gap is aligning the broader Phase 2 benchmark with the currently indexed sources, or adding a third repo-source retrieval surface so those benchmark questions become fair."

### Q: What proves this is not just architecture-on-paper?

Answer:

"Phase 1 retrieval is already measured against a saved validation run, Milvus is live locally, the API endpoint responds, and the agent can answer in grounded fallback mode even without Groq."

### Q: What would you build next?

Answer:

"First live Groq-backed validation, then repo-source retrieval or benchmark alignment, then cluster validation for kagent and KServe."

---

## 10. Demo Modes

There are two clean demo modes.

### Mode A: Safe local demo without Groq

Use when:

- you want zero external API dependency
- you need a stable fallback demo

What it proves:

- router
- retrieval
- citations
- API functionality
- degraded behavior

### Mode B: Full demo with Groq

Use when:

- you have `GROQ_API_KEY`
- you want to show the final generated answer layer

What it proves:

- everything from Mode A
- plus full answer generation
- plus true generation latency

---

## 11. Minimal Demo Command Set

If you only have a few minutes, run these:

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent/backend
docker compose ps
```

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
./venv/bin/python validation/golden_dataset_validator.py
```

```bash
cd /Users/himanshup/gsoc_kubeflow/docs-agent
export MILVUS_HOST=localhost
export MILVUS_PORT=19530
export GROQ_API_KEY=<your-groq-key>
./venv/bin/python -m agent.core.server
```

In another terminal:

```bash
curl http://localhost:8080/health
```

```bash
curl -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{"question":"What is Katib in Kubeflow?"}'
```

---

## 12. Final Recommendation

For mentor review, the best framing is:

- lead with Phase 1 evidence
- show the Phase 2 API working
- show the MCP and kagent path
- quote the retrieval metrics
- be honest that full Groq-backed and full-benchmark validation are the immediate next milestone

If you do that, the demo will feel strong, practical, and credible.
