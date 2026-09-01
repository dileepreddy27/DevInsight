# Threat model

```mermaid
flowchart TD
  R[Untrusted repository ZIP] -->|size/path/type validation| B[Trust boundary]
  B --> T[Decoded text only]
  T --> D[Deterministic detectors]
  T --> I[Search index]
  T -. instruction-like text .-> J[Prompt-injection finding]
  D --> O[Evidence with redaction]
  I --> O
  O --> C[Client]
  R -.-x E[No execution / import / build]
```

| Threat | Control | Remaining risk |
|---|---|---|
| ZIP traversal | Reject absolute paths and `..` segments | Parser defects or unusual archive metadata |
| ZIP bomb / resource exhaustion | Compressed upload, file-count, and declared uncompressed-size limits | Highly compressible files still consume bounded CPU/memory |
| Prompt injection in code/docs | Repository content is always data; instruction-like content becomes a finding | A future generative model integration must preserve this boundary |
| Secret disclosure | Credential-shaped excerpts are redacted | Deterministic patterns have false positives and false negatives |
| Code execution | No repository command, import, hook, build, or test is invoked | This guarantee depends on keeping analyzers pure |
| Cross-tenant access | Not implemented; local demo has no authentication | Must be added before any multi-user deployment |

Security reports are signals, not proof of vulnerability. Findings identify evidence and confidence and must be reviewed by a human.
