from collections import defaultdict
from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, File, HTTPException, Query, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session
from .config import settings
from .database import create_schema, get_db
from .jobs import submit_analysis
from .models import Finding, Repository, SourceFile
from .schemas import FindingOut, GraphOut, InventoryItem, RepositoryOut, SearchHit
from .services.analyzer import architecture_graph, search
from .services.ingestion import IngestedFile, UnsafeArchive, read_zip


@asynccontextmanager
async def lifespan(_: FastAPI):
    create_schema()
    yield


app = FastAPI(title="DevInsight API", version="0.1.0", description="Static, evidence-linked repository intelligence. Uploaded code is never executed.", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=list(settings.allowed_origins), allow_methods=["GET", "POST"], allow_headers=["*"])


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "execution_policy": "static-analysis-only"}


@app.post("/api/repositories", response_model=RepositoryOut, status_code=status.HTTP_202_ACCEPTED)
async def upload_repository(archive: UploadFile = File(...), db: Session = Depends(get_db)):
    if not archive.filename or not archive.filename.lower().endswith(".zip"):
        raise HTTPException(415, "Only ZIP archives are accepted")
    payload = await archive.read(settings.max_upload_bytes + 1)
    if len(payload) > settings.max_upload_bytes:
        raise HTTPException(413, "Upload-size limit exceeded")
    try:
        files = read_zip(payload, settings.max_files, settings.max_uncompressed_bytes)
    except UnsafeArchive as exc:
        raise HTTPException(400, str(exc)) from exc
    if not files:
        raise HTTPException(400, "No supported text files found")
    repository = Repository(name=archive.filename[:-4][:160], status="queued", source_type="zip")
    db.add(repository)
    db.commit()
    db.refresh(repository)
    submit_analysis(repository.id, files)
    return repository


@app.get("/api/repositories", response_model=list[RepositoryOut])
def repositories(db: Session = Depends(get_db)):
    return db.scalars(select(Repository).order_by(Repository.created_at.desc())).all()


def require_repository(repository_id: int, db: Session) -> Repository:
    repository = db.get(Repository, repository_id)
    if not repository:
        raise HTTPException(404, "Repository not found")
    return repository


@app.get("/api/repositories/{repository_id}", response_model=RepositoryOut)
def repository(repository_id: int, db: Session = Depends(get_db)):
    return require_repository(repository_id, db)


@app.get("/api/repositories/{repository_id}/inventory", response_model=list[InventoryItem])
def repository_inventory(repository_id: int, db: Session = Depends(get_db)):
    require_repository(repository_id, db)
    rows = db.scalars(select(SourceFile).where(SourceFile.repository_id == repository_id)).all()
    aggregate: dict[str, dict[str, int]] = defaultdict(lambda: {"files": 0, "lines": 0})
    for row in rows:
        aggregate[row.language]["files"] += 1
        aggregate[row.language]["lines"] += row.line_count
    return [{"language": key, **value} for key, value in sorted(aggregate.items(), key=lambda item: -item[1]["lines"])]


@app.get("/api/repositories/{repository_id}/findings", response_model=list[FindingOut])
def findings(repository_id: int, db: Session = Depends(get_db)):
    require_repository(repository_id, db)
    return db.scalars(select(Finding).where(Finding.repository_id == repository_id).order_by(Finding.id)).all()


def db_files(repository_id: int, db: Session) -> list[IngestedFile]:
    rows = db.scalars(select(SourceFile).where(SourceFile.repository_id == repository_id)).all()
    return [IngestedFile(row.path, row.content, row.sha256) for row in rows]


@app.get("/api/repositories/{repository_id}/search", response_model=list[SearchHit])
def repository_search(repository_id: int, q: str = Query(min_length=2, max_length=200), db: Session = Depends(get_db)):
    require_repository(repository_id, db)
    return search(db_files(repository_id, db), q)


@app.get("/api/repositories/{repository_id}/graph", response_model=GraphOut)
def graph(repository_id: int, db: Session = Depends(get_db)):
    require_repository(repository_id, db)
    return architecture_graph(db_files(repository_id, db))


@app.get("/api/repositories/{repository_id}/explain")
def explain(repository_id: int, q: str = Query(min_length=3, max_length=300), db: Session = Depends(get_db)):
    require_repository(repository_id, db)
    hits = search(db_files(repository_id, db), q, limit=8)
    if not hits:
        return {"answer": "No directly matching repository evidence was found.", "classification": "evidence", "citations": []}
    paths = sorted({hit["path"] for hit in hits})
    return {"answer": f"Evidence matching the question appears in {len(paths)} file(s): {', '.join(paths[:5])}. This deterministic explanation summarizes lexical matches; it does not claim semantic certainty.", "classification": "evidence-plus-bounded-inference", "citations": hits}
