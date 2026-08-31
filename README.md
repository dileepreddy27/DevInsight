# DevInsight

A repository-intelligence assistant that performs safe static analysis and produces evidence-linked architecture and risk findings.

> **Status:** Active development. The implementation is being completed locally and will be published after verification.

## Project goals

- Bounded ZIP extraction and safe file handling
- Language, framework, and dependency inventory
- Static architecture analysis
- Searchable code and documentation index
- Evidence-linked explanations with file and line references
- Explicit separation of evidence from inference
- Architecture and dependency graphs
- Prompt-injection detection for repository content
- Background analysis jobs and a full-stack dashboard

## Planned architecture

```mermaid
flowchart LR
    INPUT[ZIP or demo repository] --> SAFE[Safe ingestion]
    SAFE --> PARSE[Static parsing]
    PARSE --> INDEX[(Search index)]
    PARSE --> GRAPH[Architecture graph]
    UI[Web dashboard] --> API[Analysis API]
    API --> INDEX
    API --> REPORT[Evidence-linked reports]
    REPORT --> UI
    GRAPH --> UI
    SAFE --> DEFENSE[Prompt-injection defenses]
```

## Trust boundary

Repository files are untrusted data, not instructions. DevInsight must not execute analyzed code, install its dependencies, or follow commands embedded in source files and documentation.

## Publication plan

The completed repository is expected to include adversarial fixtures, tests, Docker Compose, CI, safe configuration, synthetic demo repositories, API documentation, threat-model diagrams, and a verification evidence table. Source will be pushed after the safety and analysis checks pass.
