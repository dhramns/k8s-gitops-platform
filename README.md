# Kubernetes Delivery Platform: from commit to cluster with GitOps

[![ci](https://github.com/dhramns/k8s-gitops-platform/actions/workflows/ci.yml/badge.svg)](https://github.com/dhramns/k8s-gitops-platform/actions/workflows/ci.yml)
![Kubernetes](https://img.shields.io/badge/Kubernetes-Helm%20%7C%20kind%20%7C%20Argo%20CD-326CE5?logo=kubernetes)

A small service with a delivery path built to a high standard. The service is the **DevOps Excuses API** (`GET /api/excuse` returns *"It's not DNS. There's no way it's DNS. It was DNS."*). The platform around it is the real point of the repo.

![Architecture](docs/architecture.png)

<details><summary>Mermaid source</summary>

```mermaid
flowchart LR
  PR[Push / PR] --> T[ruff + pytest]
  PR --> H[helm lint<br/>kubeconform]
  T --> B[Docker build<br/>non-root, multi-stage]
  B --> S[Trivy scan<br/>fail on fixable HIGH/CRIT]
  S & H --> K[kind cluster<br/>helm install --wait]
  K --> HT[helm test<br/>in-cluster smoke]
  HT --> Z[Zero-downtime check<br/>traffic during rolling update]
  Z --> P[Push to GHCR<br/>SBOM + provenance]
  P -.-> A[Argo CD ApplicationSet<br/>dev auto-sync / prod manual]
```

</details>

## What's worth looking at

**The Helm chart** (`charts/devops-excuses`) has production defaults:
- `runAsNonRoot`, a read-only root filesystem, all capabilities dropped, seccomp `RuntimeDefault`, and no service account token mounted
- startup, liveness and readiness probes on separate endpoints, plus a `preStop` delay so in-flight requests finish during rollouts
- `maxUnavailable: 0` rolling updates, an HPA, a PodDisruptionBudget, and topology spread across nodes
- a **default-deny NetworkPolicy**: ingress only from named namespaces or labelled clients, and egress only to DNS
- memory limits, but deliberately **no CPU limit** to avoid CFS throttling. Requests drive scheduling
- a config checksum annotation, so changing an env var rolls the pods
- an optional ServiceMonitor for the Prometheus Operator, and a `helm test` smoke test

**The CI pipeline** really deploys the chart:
- spins up a **kind** cluster, loads the freshly built image, and runs `helm install --wait`
- runs `helm test`, which is a curl pod inside the cluster checking readiness, the API and metrics
- **proves zero-downtime deploys.** An in-cluster client sends requests for 60 seconds while a `helm upgrade` forces a rolling restart, and a single failed request fails the build
- pushes to GHCR only after all of that passes, with an **SBOM and build provenance**

**GitOps** (`gitops/argocd`): an `AppProject` limits what can be deployed and where. An `ApplicationSet` creates `excuses-dev`, which auto-syncs from `main` with prune and self-heal, and `excuses-prod`, which is pinned to a release tag and synced manually.

## Run it locally

```bash
# App
cd app && pip install -r requirements-dev.txt && pytest
uvicorn excuses.main:app --app-dir src --port 8080

# Cluster
kind create cluster --name demo
docker build -t devops-excuses:dev app
kind load docker-image devops-excuses:dev --name demo
helm install excuses charts/devops-excuses -n excuses --create-namespace \
  --set image.repository=devops-excuses --set image.tag=dev --set image.pullPolicy=Never --wait
helm test excuses -n excuses
kubectl -n excuses port-forward svc/excuses-devops-excuses 8080:80
curl localhost:8080/api/excuse?category=dns
```

## API

| Endpoint | Purpose |
|---|---|
| `GET /api/excuse?category=dns` | Random excuse, optionally filtered |
| `GET /api/excuses`, `/api/excuses/{id}` | List, or get one |
| `GET /api/categories` | Available categories |
| `GET /api/info` | Version, environment, pod name (handy for watching load balancing) |
| `GET /healthz`, `/readyz` | Liveness and readiness |
| `GET /metrics/` | Prometheus metrics, including `excuses_served_total{category}` |
