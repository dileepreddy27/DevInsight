from dataclasses import dataclass
import hashlib
from io import BytesIO
from pathlib import PurePosixPath
import zipfile


class UnsafeArchive(ValueError):
    pass


@dataclass(frozen=True)
class IngestedFile:
    path: str
    content: str
    sha256: str


TEXT_EXTENSIONS = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".cs", ".cpp", ".cc", ".c", ".h", ".hpp",
    ".go", ".rs", ".rb", ".php", ".sql", ".md", ".txt", ".json", ".yaml", ".yml", ".toml",
    ".xml", ".html", ".css", ".scss", ".sh", ".ps1", ".gradle", ".properties", ".env.example",
}
SKIP_PARTS = {".git", "node_modules", ".next", "dist", "build", "vendor", "__pycache__"}


def _safe_path(raw: str) -> str:
    normalized = raw.replace("\\", "/")
    path = PurePosixPath(normalized)
    if path.is_absolute() or ".." in path.parts:
        raise UnsafeArchive(f"unsafe path: {raw}")
    if not path.parts:
        raise UnsafeArchive("empty archive path")
    return str(path)


def read_zip(payload: bytes, max_files: int, max_uncompressed_bytes: int) -> list[IngestedFile]:
    results: list[IngestedFile] = []
    total = 0
    try:
        archive = zipfile.ZipFile(BytesIO(payload))
    except zipfile.BadZipFile as exc:
        raise UnsafeArchive("invalid ZIP archive") from exc
    infos = [item for item in archive.infolist() if not item.is_dir()]
    if len(infos) > max_files:
        raise UnsafeArchive("archive file-count limit exceeded")
    for info in infos:
        path = _safe_path(info.filename)
        if any(part in SKIP_PARTS for part in PurePosixPath(path).parts):
            continue
        total += info.file_size
        if total > max_uncompressed_bytes:
            raise UnsafeArchive("archive uncompressed-size limit exceeded")
        suffix = PurePosixPath(path).suffix.lower()
        if suffix not in TEXT_EXTENSIONS and PurePosixPath(path).name not in {"Dockerfile", "Makefile"}:
            continue
        raw = archive.read(info)
        if b"\x00" in raw:
            continue
        text = raw.decode("utf-8", errors="replace")
        results.append(IngestedFile(path, text, hashlib.sha256(raw).hexdigest()))
    return results
