from concurrent.futures import ThreadPoolExecutor
from sqlalchemy import delete
from .database import SessionLocal
from .models import Finding, Repository, SourceFile
from .services.analyzer import analyze, language_for
from .services.ingestion import IngestedFile


executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="devinsight-analysis")


def run_analysis(repository_id: int, files: list[IngestedFile]) -> None:
    with SessionLocal() as db:
        repository = db.get(Repository, repository_id)
        if not repository:
            return
        try:
            repository.status = "analyzing"
            db.commit()
            db.execute(delete(SourceFile).where(SourceFile.repository_id == repository_id))
            for item in files:
                db.add(SourceFile(repository_id=repository_id, path=item.path, language=language_for(item.path), sha256=item.sha256, line_count=max(1, len(item.content.splitlines())), content=item.content))
            for item in analyze(files):
                db.add(Finding(repository_id=repository_id, **item))
            repository.status = "complete"
            db.commit()
        except Exception:
            db.rollback()
            repository = db.get(Repository, repository_id)
            if repository:
                repository.status = "failed"
                db.commit()


def submit_analysis(repository_id: int, files: list[IngestedFile]) -> None:
    executor.submit(run_analysis, repository_id, files)
