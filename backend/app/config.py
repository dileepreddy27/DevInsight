from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./devinsight.db")
    max_upload_bytes: int = int(os.getenv("DEVINSIGHT_MAX_UPLOAD_BYTES", 10 * 1024 * 1024))
    max_files: int = int(os.getenv("DEVINSIGHT_MAX_FILES", 2_000))
    max_uncompressed_bytes: int = int(os.getenv("DEVINSIGHT_MAX_UNCOMPRESSED_BYTES", 50 * 1024 * 1024))
    allowed_origins: tuple[str, ...] = tuple(
        origin.strip() for origin in os.getenv("DEVINSIGHT_ALLOWED_ORIGINS", "http://localhost:3000").split(",")
    )


settings = Settings()
