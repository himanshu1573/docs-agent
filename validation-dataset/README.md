# Kubeflow Docs-Agent Validation Benchmark Dataset

## Purpose
This dataset serves as a **Gold Standard Benchmark** for evaluating the accuracy and quality of the Kubeflow Documentation AI Assistant's RAG (Retrieval-Augmented Generation) responses. It contains **150 Q&A pairs** organized across 10 categories, verified against the actual source code.

## Structure

| File | Category | Questions | Focus |
|------|----------|-----------|-------|
| `01_architecture.md` | System Architecture & Design | Q1–Q15 | High-level design, schemas, blueprints |
| `02_rag_pipeline.md` | RAG Pipeline & ETL | Q16–Q30 | Pipeline components, text cleaning, chunking |
| `03_api_server.md` | API Server & Networking | Q31–Q45 | WebSocket, HTTPS, tool calling, CORS |
| `04_kubernetes_infra.md` | Kubernetes Infrastructure | Q46–Q60 | Helm, kagent, Istio, KServe |
| `05_security_agentic.md` | Security, Agentic RAG & MCP | Q61–Q75 | OWASP, guardrails, MCP, feedback loops |
| `06_edge_cases.md` | Edge Cases & Hallucination Traps | Q76–Q90 | Trick questions, common LLM errors |
| `07_code_references.md` | Code References & Initialization | Q91–Q105 | Exact code snippets, imports, init patterns |
| `08_setup_howto.md` | Setup, Configuration & Deployment | Q106–Q120 | Step-by-step guides, Docker, client code |
| `09_advanced_code.md` | Incremental Pipeline & Advanced Code | Q121–Q135 | Task ordering, state machines, data formats |
| `10_cross_component.md` | Cross-Component Integration | Q136–Q150 | Multi-file reasoning, system analysis |

**Total: 150 Q&A pairs across 10 files**

## Q&A Schema
Each question follows this structure:

```
### Q[ID]: [Question Text]
- **Category**: [category tag]
- **Difficulty**: Easy | Medium | Hard
- **Requires Tool Call**: Yes | No
- **Source File(s)**: [file path(s) containing ground truth]
- **Ground Truth Answer**: [The correct, verified answer]
- **Key Assertions**: [Specific facts the LLM response MUST contain]
- **Hallucination Traps**: [Common wrong answers to watch for]
```

## Question Distribution

| Difficulty | Count |
|-----------|-------|
| Easy | ~40 |
| Medium | ~65 |
| Hard | ~45 |

## How to Use for Benchmarking

### Step 1: Run Queries
Feed each question to the RAG system (via WebSocket, HTTPS, or MCP).

### Step 2: Evaluate Responses
For each response, check:
- ✅ **Key Assertions**: Does the response contain each required fact?
- ❌ **Hallucination Traps**: Does the response contain any known false statements?
- 📝 **Completeness**: Does it cover the ground truth answer?

### Step 3: Score
```
Per-question score = correct_assertions / total_assertions × 100
Overall score = sum(per_question_scores) / total_questions
```

### Step 4: Report
Generate a report categorizing:
- **Accurate**: Matched all key assertions
- **Partial**: Matched some key assertions
- **Hallucinated**: Triggered hallucination traps
- **Missing**: Failed to answer

## Scoring Rubric

| Score | Rating | Action |
|-------|--------|--------|
| 90-100% | 🟢 Excellent | Production ready |
| 70-89% | 🟡 Good | Minor improvements needed |
| 50-69% | 🟠 Fair | Significant gaps in knowledge |
| < 50% | 🔴 Poor | Major rework needed |

## Categories Explained

### Architecture (Q1-Q15)
Tests understanding of the overall system design, component relationships, and technical decisions.

### RAG Pipeline (Q16-Q30)
Tests knowledge of the ETL process, text processing, embedding generation, and vector storage.

### API Server (Q31-Q45)
Tests understanding of both WebSocket and HTTPS server implementations, tool calling, and message formats.

### Kubernetes Infrastructure (Q46-Q60)
Tests deployment knowledge, Helm, kagent, Istio, KServe, and operational procedures.

### Security & Agentic RAG (Q61-Q75)
Tests understanding of security measures, MCP protocol, feedback loops, and enterprise features.

### Edge Cases (Q76-Q90)
Intentionally tricky questions designed to catch hallucinations and fabricated information.

### Code References (Q91-Q105)
Questions requiring knowledge of exact code, imports, initialization patterns, and function signatures.

### Setup How-Tos (Q106-Q120)
Step-by-step deployment guides, Docker builds, client integration code, and configuration.

### Advanced Code (Q121-Q135)
Deep dives into incremental pipeline, state machines, error handling, and data flow patterns.

### Cross-Component (Q136-Q150)
Requires reasoning across multiple files to understand system-wide interactions and inconsistencies.

## Source Files Referenced

| Source File | Questions Referencing |
|------------|----------------------|
| `server/app.py` | Q2, Q3, Q10, Q32-Q34, Q38-Q40, Q43, Q45, Q91-Q92, Q95-Q96, Q125-Q126, Q131 |
| `server-https/app.py` | Q35-Q37, Q93-Q94, Q127 |
| `pipelines/kubeflow-pipeline.py` | Q8, Q16-Q17, Q19-Q22, Q24-Q25, Q27-Q30, Q99, Q102, Q124, Q129, Q134-Q135 |
| `pipelines/incremental-pipeline.py` | Q97, Q100, Q121-Q122, Q128 |
| `gsoc2026_agentic_rag.md` | Q4-Q7, Q11, Q61-Q75 |
| `manifests/inference-service.yaml` | Q2, Q13, Q56, Q85, Q90 |
| `kagent-feast-mcp/mcp-server/server.py` | Q98, Q105, Q123, Q130 |
| `kagent-feast-mcp/manifests/kagent/setup.yaml` | Q103-Q104, Q118 |
| `kagent-feast-mcp/README.md` | Q47-Q49, Q53, Q57-Q59 |
| Dockerfiles | Q44, Q88, Q105, Q107 |
| Deployment YAMLs | Q14-Q15, Q42, Q50, Q54, Q138 |
