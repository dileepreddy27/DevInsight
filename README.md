# DevInsight

**Evidence-linked repository intelligence without executing analyzed code.**

DevInsight is a full-stack portfolio capstone for understanding unfamiliar repositories safely. Upload a ZIP, then inspect language inventory, architecture signals, dependency relationships, searchable source, risk findings, improvement opportunities, and deterministic repository explanations. Every finding carries a file path and line range, labels evidence versus inference, and treats instruction-like repository text as untrusted data.

## Why this project matters

Repository understanding is often split across code search, architecture diagrams, security tools, and tribal knowledge. DevInsight demonstrates how those workflows can share one provenance model: claims are useful only when a reviewer can follow them back to source evidence.

## Engineering highlights

- **Safe ingestion:** ZIP-only input with traversal, binary, file-count, upload-size, and expansion-size controls.
- **Static intelligence:** language/line inventory, manifest detection, import graph, quality signals, credential-shaped-text detection, and lexical source search.
- **Evidence contract:** file, start line, end line, excerpt, confidence, and explicit evidence/inference wording.
- **Prompt-injection resistance:** analyzed instructions are surfaced as findings and never treated as commands.
- **Full-stack delivery:** Python 3.11+, FastAPI, SQLAlchemy, PostgreSQL, Alembic, bounded background jobs, Next.js 16/React 19, Docker Compose, and CI.
- **Honest boundary:** the current explanation endpoint is deterministic retrieval and synthesis—not a claim of hosted LLM capability.

## Quick start

```bash
docker compose up --build
```

Open `http://localhost:13002` and upload a ZIP. API docs are at `http://localhost:18082/docs`. See [the reproducible demo](docs/DEMO.md), [architecture](docs/ARCHITECTURE.md), and [threat model](docs/THREAT_MODEL.md).

For backend development, install `backend` with its `test` extra and run `pytest`. For frontend development, run `npm install`, `npm test`, and `npm run build` from `frontend`.

## Repository map

```text
backend/            FastAPI application, analysis services, migrations, tests
frontend/           Next.js dashboard and UI test
demo-repositories/  Safe and adversarial synthetic fixtures
docs/               Architecture, threat model, and demo runbook
.github/workflows/  Backend, frontend, and container CI
```

## Current limitations

- Jobs use an in-process thread pool and are not durable across API restarts.
- Search is deterministic lexical matching, not vector retrieval or semantic reranking.
- No authentication, authorization, tenant isolation, retention policy, or rate limiting is included.
- The graph recognizes a small set of common import syntaxes and may miss aliases or dynamic imports.
- Detectors are heuristics; findings need human review and are not a substitute for SAST, dependency auditing, or secret scanning.
- Local demo repositories can be uploaded as ZIPs; arbitrary server-local paths are deliberately not exposed through the API.

## Verification status

The final local evidence table is recorded in [VERIFICATION.md](VERIFICATION.md). It distinguishes observed results from configured or not-run checks. The target GitHub repository currently contains only its placeholder README; this verified source commit has not yet been pushed.
