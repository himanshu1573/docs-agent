# Phase 2 Research Notes

As of March 21, 2026, these notes capture the official interfaces and design choices used for the Phase 2 agent implementation.

## 1. Kagent CRD specification

- Kagent models the live agent as an `Agent` CRD under `kagent.dev/v1alpha2`.
- The documentation example and API reference both show a declarative agent structure with:
  - `spec.type: Declarative`
  - `spec.declarative.modelConfig`
  - `spec.declarative.tools`
  - `spec.declarative.systemMessage`
- MCP tools are not defined as standalone `Tool` CRDs. Instead, agents reference MCP servers through `tools[].type: McpServer` and then provide:
  - `mcpServer.name`
  - `mcpServer.kind: RemoteMCPServer`
  - `mcpServer.toolNames`
- Kagent also supports `headersFrom` on tool references so per-request credentials can be injected from Secrets or ConfigMaps.
- `ModelConfig` is the CRD used to define the LLM provider. For Groq, the documented fit is `provider: OpenAI` plus `spec.openAI.baseUrl: https://api.groq.com/openai/v1` because Groq exposes an OpenAI-compatible API surface.
- The `ModelConfigSpec` fields relevant to this project are:
  - `model`
  - `provider`
  - `apiKeySecret`
  - `apiKeySecretKey`
  - `openAI.baseUrl`
  - `openAI.temperature`
  - `openAI.maxTokens`
  - `openAI.timeout`

Research sources:
- [kagent Documentation Agent example](https://kagent.dev/docs/kagent/examples/documentation)
- [kagent Tools concept](https://kagent.dev/docs/kagent/concepts/tools)
- [kagent API reference](https://kagent.dev/docs/kagent/resources/api-ref)
- [kagent Bring Your Own OpenAI-compatible provider](https://kagent.dev/docs/kagent/supported-providers/byo-openai)

## 2. Intent classification / semantic routing

- The project needs three routing outcomes: `docs`, `code`, and `hybrid`.
- A lightweight router is enough for Phase 2 because the collections are already isolated and high-quality from Phase 1.
- The simplest high-quality strategy is a short LLM classification call with a low temperature and a strict output contract.
- Prompt shape selected for implementation:

```text
You are a query router for Kubeflow documentation.
Classify the following query into exactly one category:
DOCS (conceptual questions about Kubeflow features, tutorials, getting started, architecture),
CODE (questions about specific YAML manifests, Python functions, Go code, deployment configs, debugging),
or HYBRID (needs both conceptual explanation and code examples).
Respond with only one word: DOCS, CODE, or HYBRID.
Query: {query}
```

- Fallback behavior matters in production. If the classifier call fails or returns anything unexpected, `hybrid` is the safest fallback because it reduces the risk of missing the right collection entirely.

## 3. MCP tool implementation

- The Model Context Protocol standardizes tools as named capabilities with schemas and handlers.
- The official MCP quickstart shows Python server implementations exposing tools through `FastMCP`.
- The `FastMCP` pattern is well matched to this repo because function signatures and docstrings become tool metadata, which keeps the tool surface auditable and small.
- The two transports relevant here are:
  - `stdio` for local/editor integration
  - `Streamable HTTP` for Kubernetes deployment and remote agent access
- For this project, one MCP server can expose both tools:
  - `search_kubeflow_docs`
  - `search_kubeflow_code`
- Kagent integrates with MCP through `RemoteMCPServer`, so the server only needs to expose a standard MCP endpoint; Kagent discovers and invokes the named tools.

Research sources:
- [Model Context Protocol home](https://modelcontextprotocol.io)
- [MCP quickstart server guide](https://modelcontextprotocol.io/quickstart/server)
- [MCP transport specification](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports)

## 4. Groq API + llama-3.1-8b-instant

- Groq documents an OpenAI-compatible endpoint at `https://api.groq.com/openai/v1`.
- The text chat API supports standard chat completions, streaming responses, and tool use / function calling.
- For factual RAG, the safest operating mode is:
  - low temperature (`0.1` or lower)
  - explicit grounding instructions
  - a strict fallback message when context is missing
- The Phase 2 implementation uses the same Groq endpoint for both routing classification and final answer generation to keep the control plane simple.

Recommended grounded-answer system prompt:

```text
You are the Kubeflow Documentation Assistant — an expert on Kubeflow architecture, components, and deployment.
You answer questions STRICTLY based on the provided context.
Rules:
1. If the context contains the answer, provide it clearly with citations.
2. If the context does NOT contain the answer, say exactly:
   "I could not find information about this in the Kubeflow documentation. Please check https://kubeflow.org directly."
3. NEVER fabricate information, version numbers, config values, or code that is not in the context.
4. Always end your response with citations derived from the provided sources.
```

Research sources:
- [Groq Text Chat docs](https://console.groq.com/docs/text-chat)
- [Groq Tool Use docs](https://console.groq.com/docs/tool-use)
- [Groq Rate Limits docs](https://console.groq.com/docs/rate-limits)

## 5. RAGAS evaluation framework

- RAGAS provides an `evaluate()` interface for running retrieval and groundedness metrics over a dataset.
- The standard dataset shape shown in the docs is:
  - `question`
  - `ground_truth`
  - `answer`
  - `contexts`
- The four Phase 2 target metrics map cleanly to the project goals:
  - `context_precision`
  - `context_recall`
  - `faithfulness`
  - `answer_relevancy`
- The current benchmark dataset is markdown-based, so a small parser layer is needed to convert it into the tabular structure RAGAS expects.

Research sources:
- [RAGAS evaluate() reference](https://docs.ragas.io/en/stable/references/evaluate/)
- [RAGAS context precision](https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/context_precision/)
- [RAGAS context recall](https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/context_recall/)
- [RAGAS faithfulness](https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/faithfulness/)
- [RAGAS answer relevance](https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/answer_relevance/)

## 6. Design decisions for this repo

- Keep the router thin and deterministic with a single short classification call.
- Reuse the Phase 1 embedding model and hybrid reranker so query-time embeddings stay in the same vector space as indexed chunks.
- Expose both retrieval tools through one FastMCP server and let kagent select the tool name via `toolNames`.
- Separate docs and code citations in the response model, but merge them into one grounded context window for the answer generator.
- Treat `hybrid` as the safe fallback path whenever routing confidence is low or dependencies fail.

## 7. Known limitations and Phase 3 handoff

- The current answer synthesis path is optimized for correctness and observability, not complex multi-turn memory.
- The WebSocket API streams token events, but durable conversation state is not persisted yet.
- Kagent references are provided as deployment-ready CRDs, but production rollout still depends on the cluster having kagent CRDs and RBAC installed.
- RAGAS evaluation depends on a working Groq API key and live Milvus collections, so CI for these paths will need selective mocking or scheduled integration jobs in Phase 3.
