# Verification evidence

Verified locally on 2026-09-01. A configured check is not counted as verified.

| Claim/check | Status | Evidence |
|---|---|---|
| ZIP safety and analyzer unit tests | Verified | `pytest -q`: 10 passed, including traversal, excluded-directory handling, file-count, expansion-size, prompt-injection, redaction, graph, search, and inert-source cases |
| API upload → background analysis → search/explain integration | Verified | TestClient integration passed; live adversarial ZIP reached `complete`, returned 3 categories and one search citation |
| Frontend component test | Verified | `npm test`: 1 test passed without warnings |
| Next.js production build | Verified | `npm run build`: compiled, type-checked, and prerendered `/` with Next.js 16.3.4 |
| Dependency audit | Verified | `npm audit --audit-level=high`: 0 vulnerabilities; Python dependency integrity checked with `pip check` |
| Docker image build | Verified | Both Python 3.12 API and Node 22/Next.js web images built successfully |
| Alembic + PostgreSQL startup | Verified | Clean project volume migrated to `0001 (head)`; database contained one migration row and persisted repository/files/findings |
| Container end-to-end flow | Verified | Web 200, API health `ok`, `static-analysis-only`, upload/worker/persistence/findings/search all observed |
| Browser rendering | Verified | Dashboard had meaningful content, upload control, repository selector, 3 evidence cards, no error overlay, and no console errors/warnings |
| Secret hygiene scan | Verified | Credential-pattern scan found no non-fixture private keys, GitHub tokens, AWS access keys, or OpenAI-style keys |
| GitHub Actions | Unverified | Workflow is configured, but remote CI cannot be observed until publication |
| Verified source publication / deployment | Not run | The target GitHub repository exists with a placeholder README, but this verified source commit has not been pushed or deployed |
