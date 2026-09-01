# Architecture

```mermaid
flowchart LR
  U[Browser] -->|ZIP / queries| W[Next.js dashboard]
  W -->|HTTP JSON| A[FastAPI]
  A --> V[Archive validation]
  V --> Q[Bounded background worker]
  Q --> S[Static analyzers]
  S --> P[(PostgreSQL)]
  P --> X[Search / evidence API]
  X --> W
```

The API validates archive type, total upload size, file count, uncompressed size, paths, binary markers, and supported extensions. The worker stores decoded text and deterministic findings. It never invokes a compiler, package manager, shell, test runner, import system, or repository-supplied executable. Search and explanations are derived from the stored text with exact source locations.

The current job executor is intentionally local and bounded to two threads. It demonstrates asynchronous state transitions but is not durable across process restarts. A production evolution should use a durable queue, object storage, tenant isolation, row-level authorization, rate limiting, malware scanning, retention controls, and observability.

## API

FastAPI serves interactive OpenAPI documentation at `/docs` and the schema at `/openapi.json`.

- `POST /api/repositories`: accept one ZIP and queue analysis.
- `GET /api/repositories`: list analyses.
- `GET /api/repositories/{id}/inventory`: languages, files, and lines.
- `GET /api/repositories/{id}/findings`: evidence-linked risks and architecture facts.
- `GET /api/repositories/{id}/search?q=`: deterministic line search.
- `GET /api/repositories/{id}/explain?q=`: bounded evidence summary with citations.
- `GET /api/repositories/{id}/graph`: file import graph.
