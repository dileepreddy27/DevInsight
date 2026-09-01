# Reproducible demo

1. Run `docker compose up --build`.
2. Open `http://localhost:13002`; API documentation is at `http://localhost:18082/docs`.
3. ZIP the contents of `demo-repositories/safe-service` and upload it.
4. Select the completed analysis to inspect language inventory and manifest evidence.
5. Upload a ZIP of `demo-repositories/adversarial` to show prompt-injection isolation and credential-shaped-text redaction.
6. Call `/api/repositories/{id}/search?q=greeting`, `/explain?q=greeting`, and `/graph` to inspect line-linked search, bounded explanation, and import edges.

Do not present the analyzer as a security scanner or the deterministic explanation endpoint as a hosted LLM. Screenshots should be captured only after this flow is run successfully on the target machine.
