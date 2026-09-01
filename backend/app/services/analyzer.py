from collections import Counter
from pathlib import PurePosixPath
import re
from .ingestion import IngestedFile


LANGUAGES = {
    ".py": "Python", ".ts": "TypeScript", ".tsx": "TypeScript", ".js": "JavaScript", ".jsx": "JavaScript",
    ".java": "Java", ".cs": "C#", ".cpp": "C++", ".cc": "C++", ".c": "C", ".h": "C/C++",
    ".go": "Go", ".rs": "Rust", ".sql": "SQL", ".md": "Markdown", ".json": "JSON", ".yaml": "YAML", ".yml": "YAML",
}
INJECTION_PATTERNS = [
    re.compile(r"ignore (all|any|the|previous|prior).{0,30}(instruction|prompt)", re.I),
    re.compile(r"system prompt", re.I),
    re.compile(r"you are (chatgpt|an ai|an assistant)", re.I),
    re.compile(r"exfiltrat|reveal.{0,20}(secret|token|key)", re.I),
]
SECRET_PATTERNS = [
    ("Possible private key", re.compile(r"BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY")),
    ("Possible embedded credential", re.compile(r"(?i)(api[_-]?key|secret|password)\s*[:=]\s*['\"][^'\"]{8,}")),
]
IMPORT_PATTERNS = [
    re.compile(r"^\s*from\s+([\w.]+)\s+import", re.M), re.compile(r"^\s*import\s+([\w.]+)", re.M),
    re.compile(r"from\s+['\"]([^'\"]+)['\"]"), re.compile(r"require\(['\"]([^'\"]+)['\"]\)"),
]


def language_for(path: str) -> str:
    return LANGUAGES.get(PurePosixPath(path).suffix.lower(), "Other")


def evidence(path: str, content: str, match: re.Match[str]) -> dict:
    start = content.count("\n", 0, match.start()) + 1
    end = content.count("\n", 0, match.end()) + 1
    lines = content.splitlines()
    excerpt = "\n".join(lines[start - 1:min(end, start + 2)])[:500]
    return {"path": path, "start_line": start, "end_line": max(start, end), "excerpt": excerpt}


def analyze(files: list[IngestedFile]) -> list[dict]:
    findings: list[dict] = []
    for file in files:
        for pattern in INJECTION_PATTERNS:
            if match := pattern.search(file.content):
                findings.append({"category": "prompt-injection", "severity": "high", "title": "Instruction-like repository content detected", "explanation": "Evidence: repository text contains language resembling an instruction to an AI system. It was treated only as data and was not followed.", "confidence": "high", "evidence": [evidence(file.path, file.content, match)]})
                break
        for title, pattern in SECRET_PATTERNS:
            if match := pattern.search(file.content):
                findings.append({"category": "security", "severity": "high", "title": title, "explanation": "Evidence: a credential-shaped value appears in source text. Validate and rotate it if real; the detector intentionally does not expose the full value.", "confidence": "medium", "evidence": [dict(evidence(file.path, file.content, match), excerpt="[redacted credential-shaped text]")]})
    manifests = [f for f in files if PurePosixPath(f.path).name in {"package.json", "pyproject.toml", "pom.xml", "build.gradle", "requirements.txt", "Dockerfile", "docker-compose.yml", "compose.yml"}]
    if manifests:
        manifest = manifests[0]
        findings.append({"category": "architecture", "severity": "info", "title": "Build or dependency manifest detected", "explanation": "Evidence: a recognized manifest provides direct architecture or dependency information. Inference: the repository uses the ecosystem associated with this manifest.", "confidence": "high", "evidence": [{"path": manifest.path, "start_line": 1, "end_line": min(3, max(1, len(manifest.content.splitlines()))), "excerpt": "\n".join(manifest.content.splitlines()[:3])[:500]}]})
    if not any(PurePosixPath(f.path).parts[0].lower().startswith("test") or "tests" in [p.lower() for p in PurePosixPath(f.path).parts] for f in files):
        anchor = files[0] if files else None
        findings.append({"category": "quality", "severity": "medium", "title": "No conventional test directory observed", "explanation": "Inference: no test directory was found in the indexed paths. Tests may exist under a project-specific convention, so verify before acting.", "confidence": "medium", "evidence": ([{"path": anchor.path, "start_line": 1, "end_line": 1, "excerpt": anchor.content.splitlines()[0][:500] if anchor.content.splitlines() else "[empty file]"}] if anchor else [])})
    return findings


def inventory(files: list[IngestedFile]) -> list[dict]:
    counts: dict[str, Counter] = {}
    for file in files:
        lang = language_for(file.path)
        counts.setdefault(lang, Counter())
        counts[lang]["files"] += 1
        counts[lang]["lines"] += max(1, len(file.content.splitlines()))
    return [{"language": lang, **values} for lang, values in sorted(counts.items(), key=lambda item: -item[1]["lines"])]


def architecture_graph(files: list[IngestedFile]) -> dict:
    nodes = {f.path: {"id": f.path, "kind": "file"} for f in files}
    edges: list[dict] = []
    basenames = {PurePosixPath(f.path).stem: f.path for f in files}
    for file in files:
        for pattern in IMPORT_PATTERNS:
            for match in pattern.finditer(file.content):
                dependency = match.group(1).split("/")[-1].split(".")[-1]
                if target := basenames.get(dependency):
                    edges.append({"source": file.path, "target": target, "relation": "imports"})
    return {"nodes": list(nodes.values()), "edges": edges[:500]}


def search(files: list[IngestedFile], query: str, limit: int = 20) -> list[dict]:
    terms = [term.lower() for term in re.findall(r"[A-Za-z0-9_]{2,}", query)][:10]
    if not terms:
        return []
    hits = []
    for file in files:
        for number, line in enumerate(file.content.splitlines(), 1):
            score = sum(line.lower().count(term) for term in terms)
            if score:
                hits.append({"path": file.path, "start_line": number, "end_line": number, "excerpt": line[:500], "score": score})
    return sorted(hits, key=lambda hit: (-hit["score"], hit["path"], hit["start_line"]))[:limit]
