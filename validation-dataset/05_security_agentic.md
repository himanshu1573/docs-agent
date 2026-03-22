# Category 5: Security, Agentic RAG & MCP

---

### Q61: What are the OWASP LLM Top 10 mitigations implemented?

- **Category**: Security
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: Three OWASP mitigations: (1) Prompt Injection & System Prompting — properly scoped secure system prompt with strict behavior boundaries, segregated system prompts, structural boundary markers for user input, and a lightweight classifier before LLM, (2) Excessive Agency — agent service account operates with least privilege, MCP tools have zero write access (strictly Read-Only), (3) Data/Model Poisoning — KFP pipelines enforce cryptographic signature checks on source repos.
- **Key Assertions**:
  - Three specific OWASP categories addressed
  - MCP tools are strictly READ-ONLY
  - Cryptographic signature checks on source repos
  - Lightweight classifier for input sanitization
  - Principle of least privilege for service accounts
- **Hallucination Traps**: Tools have ZERO write access. The classifier is lightweight, NOT a full LLM.

---

### Q62: What guardrail model is proposed for output filtering?

- **Category**: Security
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: A fast, local guardrail model (e.g., Llama-Guard or explicit heuristics) deployed natively in KServe that intercepts LLM outputs to strip toxic/violent language and ensure Kubeflow brand safety. The guardrail is deployed as a separate KServe service intercepting outputs.
- **Key Assertions**:
  - Llama-Guard or heuristics-based
  - Deployed in KServe natively
  - Intercepts OUTPUT (not input)
  - Purpose: strip toxic/violent language + brand safety
  - Fast and local (not remote API)
- **Hallucination Traps**: The guardrail filters OUTPUTS, NOT just inputs. It is NOT an external API like OpenAI moderation.

---

### Q63: How does the system handle idempotent deployments?

- **Category**: Security
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: All Helm charts and Terraform modules utilize remote state and declarative drift detection. Deployments are designed to run safely in automated git-sync modes (e.g., ArgoCD) without mutating persistent data destructively. This ensures repeated deployments produce the same result.
- **Key Assertions**:
  - Remote state for Helm/Terraform
  - Declarative drift detection
  - Safe for ArgoCD git-sync
  - Does NOT mutate persistent data destructively
- **Hallucination Traps**: NOT just about Helm — includes Terraform. ArgoCD is the example git-sync tool, NOT FluxCD.

---

### Q64: What retry logic and error handling strategy is specified?

- **Category**: Security
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: Robust retry logic with exponential backoff and jitter for Vector DB retrievals and LLM API timeouts. If tools strictly fail, the agent transparently degrades by informing the user: "Live code context is currently unreachable." The agent does NOT crash — it gracefully handles failures.
- **Key Assertions**:
  - Exponential backoff WITH jitter
  - Applies to Vector DB and LLM API calls
  - Graceful degradation (NOT crash)
  - Specific message: "Live code context is currently unreachable"
- **Hallucination Traps**: Uses jitter (NOT simple fixed backoff). Degradation message is specific text, NOT a generic error.

---

### Q65: What observability and telemetry tracing is recommended?

- **Category**: Security
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: End-to-end OpenTelemetry (OTel) distributed tracing tracking: Frontend Request → Agent Routing → Vector DB Query Latency → LLM Generation Time. This enables graphing bottleneck latency and debugging complex hallucination chains. CI/CD includes telemetry validation mocked in CI to ensure OTel spans propagate correctly.
- **Key Assertions**:
  - Uses OpenTelemetry (OTel)
  - Four-stage tracing: Frontend → Routing → VectorDB → LLM
  - Purpose: latency bottlenecks + hallucination debugging
  - OTel spans validated in CI mocks
- **Hallucination Traps**: Uses OpenTelemetry, NOT Jaeger directly. NOT Prometheus for tracing (that's for metrics).

---

### Q66: How does the feedback loop and golden dataset construction work?

- **Category**: Agentic RAG
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: The frontend UI includes a thumbs up/down feedback mechanism. All inputs and outputs are logged. A server-side webhook collects three data points: the prompt, the traced vector context retrieved, and the agent's faulty response. This data constructs a "golden dataset" used to manually fix outputs or automatically fine-tune the LLM (adjusting retrieval logic, optimizing temperatures, shifting weights). These efforts integrate with Katib for hyperparameter tuning over the RAG architecture.
- **Key Assertions**:
  - Thumbs up/down in UI
  - Webhook collects: prompt + vector context + response
  - Golden dataset for both manual fixes and auto-tuning
  - Integrates with Katib for hyperparameter tuning
  - Three optimization targets: retrieval logic, temperature, weights
- **Hallucination Traps**: Katib is used for tuning, NOT MLflow. Data is server-side collected, NOT just client-side.

---

### Q67: What continuous evaluation frameworks are recommended?

- **Category**: Agentic RAG
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: Both offline and online evaluation using frameworks like RAGAS, LangSmith, or TruLens. Metrics measured: context precision, answer recall, and factual groundedness. Purpose: ensure model drifts or bad documentation updates don't silently degrade response quality over time.
- **Key Assertions**:
  - Three framework options: RAGAS, LangSmith, TruLens
  - Both offline AND online evaluation
  - Three metrics: context precision, answer recall, factual groundedness
  - Guards against model drift and bad doc updates
- **Hallucination Traps**: NOT just offline evaluation — includes online. RAGAS is NOT the only option.

---

### Q68: What data isolation and multi-tenancy approach is proposed?

- **Category**: Security
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: Physical or logical isolation of Vector Collections. The "Documentation" collection and "Release Code" collection have separated RBAC and indexing to prevent "noisy neighbor" semantic overlap. For multi-tenant support (separate Kubeflow Sub-projects), namespace-level vector isolation prevents cross-contamination.
- **Key Assertions**:
  - Physical OR logical collection isolation
  - Separate RBAC per collection
  - Prevents noisy neighbor semantic overlap
  - Namespace-level isolation for multi-tenancy
  - Docs and Code are separate collections
- **Hallucination Traps**: NOT a single unified collection. Isolation can be physical OR logical (both options).

---

### Q69: What cost monitoring and alerting is planned?

- **Category**: Security
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: Strict cost-monitoring dashboards (integrating with Kubecost or native OCI billing metrics). Automated OCI budget alerts trigger Webhooks (e.g., PagerDuty/Slack) if daily LLM inference or vector storage costs exceed predefined thresholds. Maintainers can defensively scale down or enforce stricter rate limits.
- **Key Assertions**:
  - Kubecost or OCI billing integration
  - Automated budget alerts via webhooks
  - PagerDuty or Slack notifications
  - Two cost categories: LLM inference + vector storage
  - Response: scale down or rate limit
- **Hallucination Traps**: Primary cloud is OCI, NOT AWS/GCP. Alerts are automated, NOT manual.

---

### Q70: What user authentication and rate limiting system is proposed?

- **Category**: Security
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: Login required for both Development MCP and Website Frontend. Rate limiting and daily token quotas enforced via middleware (e.g., Litellm). Goals: prevent budget exhaustion, gather telemetry on usage patterns, invite users to Kubeflow mailing list. Target: up to 1,000 concurrent users. Future: tiered API credits for maintainers, GSoC students, and core contributors. Authentication uses standard OAuth2 proxy logic.
- **Key Assertions**:
  - Login required for BOTH MCP and frontend
  - Rate limiting via Litellm middleware
  - Target: 1,000 concurrent users
  - Tiered credits: maintainers, GSoC, contributors
  - OAuth2 proxy for authentication
- **Hallucination Traps**: 1,000 is the target, NOT current capacity. Litellm is the middleware, NOT a custom solution.

---

### Q71: What is the MCP (Model Context Protocol) and its role?

- **Category**: Agentic RAG
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: MCP standardizes agent-to-tool communication, limiting arbitrary remote code execution by confining tool calls to predefined schemas. Traffic between agent, tools, and Vector DB is secured via Istio sidecars enforcing mTLS policies. MCP enables the "Bring Your Own Agent" experience where developers register the hosted docs-agent MCP in IDEs like Cursor, Windsurf, or Claude Desktop.
- **Key Assertions**:
  - Standardizes agent-to-tool communication
  - Confines tool calls to predefined schemas
  - Secured via Istio mTLS
  - Enables BYO Agent in IDEs
  - Supported IDEs: Cursor, Windsurf, Claude Desktop
- **Hallucination Traps**: MCP is NOT a custom protocol — it's standardized. It does NOT allow arbitrary code execution.

---

### Q72: How does the IDE integration ("BYO Agent") experience work?

- **Category**: Agentic RAG
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: Three steps: (1) Developer Registration — authenticates via kubeflow.org auth flow (same as web agent), profile generates API key/token, (2) MCP Configuration — adds URL and API Token to IDE's MCP configuration file, (3) Direct Architecture Access — local code agent autonomously routes queries to Kubeflow-hosted MCP for codebase snippets, GitHub issues, and vectorized docs. Key principle: uses local LLM compute for synthesis, remote infrastructure only for high-fidelity retrieval.
- **Key Assertions**:
  - Same auth as web agent (kubeflow.org)
  - Profile generates API key/token
  - Three steps: register, configure, access
  - Local compute for synthesis, remote for retrieval
  - Bypasses web UI entirely
- **Hallucination Traps**: Uses the SAME auth as web (NOT separate). Compute split: local for synthesis, remote for retrieval (NOT all remote).

---

### Q73: What UI/UX expectations are defined for the frontend chat?

- **Category**: Agentic RAG
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: The UI has four components: (1) Thinking Phase — shows user query pill, action updates, search execution boxes with magnifying glass and green checkmark, source citations with blue document icons, (2) Answer Phase — direct answer first, section headings (H2/H3), bold lead-ins with colons, bulleted lists, inline links with ↗ arrow icons, ends with "Learn more" link, (3) Utility Footer — thumbs up/down feedback on left, copy to clipboard on right, (4) General Styling — dark mode, high-contrast white/light-gray text, blue for interactive elements, green for success indicators.
- **Key Assertions**:
  - Shows "thinking" process transparently
  - Search boxes with magnifying glass + green checkmark
  - Dark mode theme
  - Blue for interactive elements, green for success
  - Feedback: thumbs up/down + copy
- **Hallucination Traps**: NOT a light theme — it's dark mode. The icons are specific: magnifying glass + checkmark.

---

### Q74: What CI/CD and code scanning infrastructure is specified?

- **Category**: Security
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: Custom agent code scanned on PR via SonarQube or Trivy for vulnerabilities. Telemetry validation is mocked in CI to ensure OpenTelemetry spans correctly propagate. Container builds happen in GitHub Actions workflows. All code contributions must be tied to tracked issues referencing the parent design document.
- **Key Assertions**:
  - SonarQube or Trivy for vulnerability scanning
  - Scanned on PR (not just main)
  - OTel spans validated in CI mocks
  - GitHub Actions for CI/CD
  - Contributions must reference tracked issues
- **Hallucination Traps**: Uses SonarQube OR Trivy (both options). Scanning happens per PR, NOT daily.

---

### Q75: What WebSocket and stateful connection considerations are discussed?

- **Category**: Agentic RAG
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `gsoc2026_agentic_rag.md`
- **Ground Truth Answer**: Complex agent reasoning loops may cause standard HTTP request/response to timeout. The system explores WebSockets or Server-Sent Events (SSE) for long-lived streaming connections. For state management across stateless backend pods, a Connection DB (Redis or dedicated PostgreSQL table) is proposed to persist conversation thread IDs and connection state for human-in-the-loop reasoning.
- **Key Assertions**:
  - WebSockets or SSE for long-lived connections
  - HTTP may timeout for complex reasoning
  - Connection DB: Redis or PostgreSQL
  - Purpose: conversation thread IDs + connection state
  - Supports human-in-the-loop reasoning
- **Hallucination Traps**: Redis is one OPTION, NOT the decided technology. PostgreSQL is also an option.
