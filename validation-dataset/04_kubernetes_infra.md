# Category 4: Kubernetes Infrastructure

---

### Q46: How do you install Milvus on Kubernetes using Helm?

- **Category**: K8s Infrastructure
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `README.md`
- **Ground Truth Answer**: Add the Helm repo with `helm repo add milvus https://milvus-io.github.io/milvus-helm/` then `helm repo update`. Install with: `helm upgrade --install my-release zilliztech/milvus -n docs-agent` with flags: `cluster.enabled=false`, `standalone.enabled=true`, `etcd.replicaCount=1`, `etcd.persistence.enabled=false`, `minio.mode=standalone`, `minio.replicas=1`, `pulsar.enabled=false`, `pulsarv3.enabled=false`, and `standalone.podAnnotations."sidecar.istio.io/inject"="false"`.
- **Key Assertions**:
  - Uses zilliztech/milvus chart (NOT milvus/milvus)
  - Standalone mode (NOT cluster mode)
  - Single etcd replica with persistence disabled
  - Pulsar and PulsarV3 both disabled
  - Istio sidecar injection disabled via pod annotation
- **Hallucination Traps**: The Helm repo is from zilliztech, NOT from milvus directly. Pulsar is disabled (NOT needed for standalone).

---

### Q47: What is the kagent deployment process?

- **Category**: K8s Infrastructure
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `kagent-feast-mcp/README.md`
- **Ground Truth Answer**: kagent is deployed in two Helm steps: (1) Install CRDs: `helm install kagent-crds oci://ghcr.io/kagent-dev/kagent/helm/kagent-crds`, (2) Install controller with many agents disabled: `helm install kagent oci://ghcr.io/kagent-dev/kagent/helm/kagent`. The install disables 8 built-in agents (argo-rollouts, cilium-debug, cilium-manager, cilium-policy, helm, istio, k8s, kgateway) and 3 tools (grafana-mcp, querydoc, observability). Then apply custom agent config with `kubectl apply -f manifests/kagent/setup.yaml`. Access via port-forward to kagent-ui on port 8080.
- **Key Assertions**:
  - Two Helm installs: CRDs then controller
  - Uses OCI registry (ghcr.io)
  - Disables 8 built-in agents
  - Disables 3 tools (grafana-mcp, querydoc, observability-agent)
  - Custom config applied separately via kubectl
  - UI on port 8080
- **Hallucination Traps**: NOT a single Helm install — requires TWO separate installs. Does NOT enable all agents.

---

### Q48: What Istio AuthorizationPolicies are needed for Milvus?

- **Category**: K8s Infrastructure
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `kagent-feast-mcp/README.md`
- **Ground Truth Answer**: Three AuthorizationPolicies are needed when Istio sidecars are present (pods showing 2/2): (1) `allow-milvus-standalone` — allows access to Milvus on ports 19530 and 9091, (2) `allow-milvus-etcd` — allows access to etcd on ports 2379 and 2380, (3) `allow-milvus-minio` — allows access to MinIO on ports 9000 and 9001. These are needed because the cluster's `global-deny-all` policy blocks traffic by default.
- **Key Assertions**:
  - Three policies for: Milvus, etcd, MinIO
  - Milvus ports: 19530 (gRPC) and 9091 (health)
  - etcd ports: 2379 and 2380
  - MinIO ports: 9000 and 9001
  - Only needed when Istio sidecars are present (2/2 pods)
- **Hallucination Traps**: NOT needed when pods show 1/1 (no sidecar). Does NOT open all ports — only specific ones.

---

### Q49: How do you troubleshoot Milvus RBAC access denied issues?

- **Category**: K8s Infrastructure
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `kagent-feast-mcp/README.md`
- **Ground Truth Answer**: Use kubectl port-forward to isolate: `kubectl port-forward deployment/milvus-standalone 19530:19530 &`. Then test connection with pymilvus to localhost:19530. If port-forward works but direct connection fails, the issue is Istio blocking traffic — fix by applying the AuthorizationPolicies from `manifests/istio/`. Kill the port-forward with `kill %1`.
- **Key Assertions**:
  - Use port-forward to bypass Istio for diagnosis
  - If port-forward works but direct fails → Istio issue
  - Fix by applying AuthorizationPolicies
  - Port 19530 for Milvus gRPC
- **Hallucination Traps**: The issue is NOT Milvus authentication — it's Istio network policy. Fix is NOT to disable Istio.

---

### Q50: What security context is applied to the API deployments?

- **Category**: K8s Infrastructure
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/deployment.yaml`, `server-https/deployment.yaml`
- **Ground Truth Answer**: Both deployments have: `allowPrivilegeEscalation: false`, `runAsNonRoot: true`, `runAsUser: 1000`, and `capabilities.drop: ["ALL"]`. The WS-proxy deployment additionally includes a volume mount for HuggingFace cache with an emptyDir volume limited to 5Gi. Both use `RollingUpdate` strategy with `maxUnavailable: 0` and `maxSurge: 1` for zero-downtime deployments.
- **Key Assertions**:
  - No privilege escalation
  - Runs as non-root user 1000
  - Drops ALL capabilities
  - Zero-downtime rolling updates
  - WS-proxy has 5Gi emptyDir volume
- **Hallucination Traps**: Does NOT run as root. Does NOT use `privileged: true`. The emptyDir is NOT a PVC.

---

### Q51: What are the debug commands for checking system status?

- **Category**: K8s Infrastructure
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `README.md`
- **Ground Truth Answer**: Four main debug commands: (1) Check Milvus: `kubectl get pods -n docs-agent | grep milvus`, (2) Check KServe: `kubectl get inferenceservice -n docs-agent`, (3) Check API logs: `kubectl logs -f deployment/docs-assistant-api`, (4) Test Milvus connection: `python -c "from pymilvus import connections; connections.connect('default', host='your-milvus-host', port='19530'); print('Connected!')"`.
- **Key Assertions**:
  - Uses kubectl get pods for Milvus
  - Uses kubectl get inferenceservice for KServe
  - Uses kubectl logs -f for streaming logs
  - Python one-liner to test Milvus
- **Hallucination Traps**: KServe uses `inferenceservice` resource type, NOT `deployment`. Milvus test uses pymilvus, NOT curl.

---

### Q52: How is Milvus external access configured?

- **Category**: K8s Infrastructure
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `README.md`
- **Ground Truth Answer**: For external access (e.g., from different clusters), expose the Milvus service using: `kubectl expose service my-release-milvus --name milvus-external --type=NodePort --port=19530`. The internal connection uses the DNS name `my-release-milvus.docs-agent.svc.cluster.local` on port 19530.
- **Key Assertions**:
  - Uses NodePort service type for external access
  - Port 19530
  - New service name: milvus-external
  - Internal DNS: my-release-milvus.docs-agent.svc.cluster.local
- **Hallucination Traps**: External access uses NodePort, NOT LoadBalancer or Ingress. The original service is NOT modified.

---

### Q53: What are the kagent cleanup steps?

- **Category**: K8s Infrastructure
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `kagent-feast-mcp/README.md`
- **Ground Truth Answer**: Cleanup in order: (1) Uninstall kagent controller: `helm uninstall kagent`, (2) Delete all CRs: `kubectl delete agent,remotemcpserver,modelconfig --all`, (3) Uninstall Milvus: `helm uninstall milvus`, (4) Delete leftover PVCs: `kubectl delete pvc -l app.kubernetes.io/instance=milvus`, (5) Delete MCP server: `kubectl delete -f manifests/mcp-server/mcp-server.yaml`, (6) Delete Istio policies: `kubectl delete -f manifests/istio/`.
- **Key Assertions**:
  - 6 cleanup steps in specific order
  - Helm uninstall for kagent and Milvus
  - Explicit PVC deletion for Milvus data
  - Deletes three CRD types: agent, remotemcpserver, modelconfig
- **Hallucination Traps**: PVCs are NOT auto-deleted with Helm uninstall. CRDs include remotemcpserver (NOT just agent).

---

### Q54: What are the deployment environment variables for the WS-proxy?

- **Category**: K8s Infrastructure
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `server/deployment.yaml`
- **Ground Truth Answer**: The WS-proxy deployment sets these env vars: KSERVE_URL (http://llama.docs-agent.svc.cluster.local/openai/v1/chat/completions), MODEL (llama3.1-8B), PORT (8000), PYTHONUNBUFFERED (1), HF_HOME (/home/appuser/.cache/huggingface), TRANSFORMERS_CACHE (/home/appuser/.cache/huggingface), SENTENCE_TRANSFORMERS_HOME (/home/appuser/.cache/sentence_transformers), XDG_CACHE_HOME (/home/appuser/.cache).
- **Key Assertions**:
  - 8 environment variables total
  - KSERVE_URL uses internal K8s DNS
  - PYTHONUNBUFFERED=1 for real-time logging
  - Four cache-related env vars for ML models
  - All cache paths under /home/appuser/.cache/
- **Hallucination Traps**: The KSERVE_URL includes `/openai/v1/chat/completions` path. PYTHONUNBUFFERED is set for logging, NOT performance.

---

### Q55: What is the KServe ServingRuntime configuration?

- **Category**: K8s Infrastructure
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `manifests/serving-runtime.yaml`
- **Ground Truth Answer**: The ServingRuntime named `llm-runtime` in namespace `docs-agent` uses apiVersion `serving.kserve.io/v1alpha1`. It supports the `huggingface` model format (version "1") with autoSelect=true. The container uses image `kserve/huggingfaceserver:latest-gpu` with command `["python", "-m", "huggingfaceserver"]`. Resources: requests 4 CPU, 16Gi memory, 1 GPU; limits 6 CPU, 24Gi memory, 1 GPU.
- **Key Assertions**:
  - Name: llm-runtime
  - API version: v1alpha1 (NOT v1beta1)
  - Image: kserve/huggingfaceserver:latest-gpu
  - Command runs huggingfaceserver module
  - Model format: huggingface with autoSelect
- **Hallucination Traps**: ServingRuntime API is v1alpha1, InferenceService API is v1beta1 — they are DIFFERENT. Image is NOT a vLLM image directly.

---

### Q56: How does the InferenceService enable tool calling?

- **Category**: K8s Infrastructure
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `manifests/inference-service.yaml`
- **Ground Truth Answer**: Tool calling is enabled through three vLLM arguments in the InferenceService args: `--enable-auto-tool-choice` (enables automatic tool call detection), `--tool-call-parser=llama3_json` (uses Llama 3 JSON format for parsing tool calls), and `--enable-tool-call-parser` (enables the tool call parser). Additionally, `--max-model-len=32768` sets the context window and `--gpu-memory-utilization=0.90` allocates 90% GPU memory.
- **Key Assertions**:
  - Three tool-related args
  - Parser is llama3_json
  - max-model-len is 32768
  - gpu-memory-utilization is 0.90
  - Backend is vllm
- **Hallucination Traps**: The parser is `llama3_json`, NOT `hermes` or `default`. These are vLLM args, NOT KServe native features.

---

### Q57: What placeholders need to be customized before deployment?

- **Category**: K8s Infrastructure
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `kagent-feast-mcp/README.md`
- **Ground Truth Answer**: Three main placeholders: (1) `<YOUR_NAMESPACE>` — any K8s namespace, used in manifests, setup.yaml, Istio policies, and all kubectl commands, (2) `<YOUR_DOCKERHUB_USERNAME>` — Docker Hub registry account, used for building and pushing MCP image, referenced in mcp-server.yaml, (3) `<YOUR_GROQ_API_KEY>` — Groq API key (or other OpenAI-compatible provider), used in setup.yaml under stringData.GROQ_API_KEY for the ModelConfig Secret.
- **Key Assertions**:
  - Three placeholders to fill
  - Namespace used across multiple files
  - Docker username for MCP server image
  - Groq key stored as K8s Secret
  - feast_repo/ folder is legacy/example and NOT required
- **Hallucination Traps**: The LLM key is for Groq (NOT OpenAI directly). The feast_repo is NOT required for standard setup.

---

### Q58: What is the complete MCP server deployment flow?

- **Category**: K8s Infrastructure
- **Difficulty**: Medium
- **Requires Tool Call**: Yes
- **Source File(s)**: `kagent-feast-mcp/README.md`
- **Ground Truth Answer**: From the mcp-server/ directory: (1) Build the Docker image: `docker build -t <USERNAME>/mcp-kubeflow-docs:latest .`, (2) Push to registry: `docker push <USERNAME>/mcp-kubeflow-docs:latest`, (3) Update the image reference in manifests/mcp-server/mcp-server.yaml, (4) Deploy with `kubectl apply -f manifests/mcp-server/mcp-server.yaml`, (5) Verify with `kubectl get pods -l app=mcp-kubeflow-docs`.
- **Key Assertions**:
  - Image name: mcp-kubeflow-docs
  - Build from mcp-server/ directory
  - Must update manifest with actual image name
  - Verify with label selector app=mcp-kubeflow-docs
- **Hallucination Traps**: Image is NOT pre-built — must build and push yourself. The manifest must be UPDATED with your username.

---

### Q59: What are the seven steps in the full kagent deployment guide?

- **Category**: K8s Infrastructure
- **Difficulty**: Hard
- **Requires Tool Call**: Yes
- **Source File(s)**: `kagent-feast-mcp/README.md`
- **Ground Truth Answer**: (1) Install Milvus via Helm with standalone config, (2) Apply Istio AuthorizationPolicies if sidecars present, (3) Test Milvus connection via pymilvus, (4) Run the KFP Pipeline — compile and upload to KFP dashboard, (5) Build, push, and deploy MCP Server, (6) Install kagent (CRDs + controller) via Helm with disabled built-in agents, then apply custom setup.yaml, (7) Access kagent UI via port-forward on port 8080.
- **Key Assertions**:
  - 7 distinct steps in order
  - Istio policies BEFORE KFP pipeline
  - KFP pipeline runs BEFORE MCP server deployment
  - kagent installed AFTER MCP server
  - UI accessed via port-forward
- **Hallucination Traps**: Order matters — Milvus FIRST, kagent LAST. KFP pipeline is step 4, NOT step 6.

---

### Q60: What are the prerequisites for deploying the docs-agent system?

- **Category**: K8s Infrastructure
- **Difficulty**: Easy
- **Requires Tool Call**: Yes
- **Source File(s)**: `README.md`, `kagent-feast-mcp/README.md`
- **Ground Truth Answer**: Prerequisites include: Kubernetes cluster (1.20+), Helm 3.x, Kubeflow Pipelines, GPU nodes (for LLM inference), SSL certificate (for HTTPS API), Python 3.9+, kubectl access, a Groq API key (or OpenAI-compatible LLM provider), and container registry access. The system is primarily deployed on Oracle Cloud Infrastructure (OCI) community cluster.
- **Key Assertions**:
  - Kubernetes 1.20+
  - Helm 3.x
  - GPU nodes required
  - SSL certificate required for HTTPS
  - Python 3.9+
  - Primary deployment on OCI
- **Hallucination Traps**: Does NOT require GKE or EKS specifically. Primary cloud is OCI (Oracle), NOT AWS or GCP.
