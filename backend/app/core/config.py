"""Application configuration using Pydantic Settings.

Loads environment variables from project root `.env` / `.env.local` (if present).
Never logs or prints secrets.
"""

from __future__ import annotations

import secrets
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlparse, urlunparse

from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
for env_file in (ROOT_DIR / ".env.local", ROOT_DIR / ".env"):
    if env_file.exists():
        load_dotenv(env_file, override=False)


def _normalize_postgres_url(raw_url: str, target_db: str) -> str:
    """Convert postgres/postgresql URI to SQLAlchemy psycopg3 format targeting `target_db`."""
    if not raw_url:
        return ""
    parsed = urlparse(raw_url)
    scheme = parsed.scheme
    if scheme in ("postgres", "postgresql"):
        scheme = "postgresql+psycopg"
    path = f"/{target_db}" if target_db else parsed.path
    return urlunparse(parsed._replace(scheme=scheme, path=path))


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(str(ROOT_DIR / ".env.local"), str(ROOT_DIR / ".env")),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "MediLens"
    APP_ENV: str = "development"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api"

    # Neon PostgreSQL
    DATABASE_URL: str = ""
    DATABASE_URL_UNPOOLED: str = ""
    NEON_DATABASE_NAME: str = "medilens_db"
    NEON_BRANCH: str = "production"
    NEON_BRANCH_ID: str = ""

    # JWT Authentication
    JWT_SECRET_KEY: str = ""
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # CORS
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Private Local Storage
    STORAGE_BACKEND: str = "local"
    LOCAL_STORAGE_PATH: str = str(ROOT_DIR / "storage")
    MAX_UPLOAD_SIZE_MB: int = 20

    # Google / Firebase OAuth Sign-In (optional)
    GOOGLE_CLIENT_ID: str = ""
    FIREBASE_PROJECT_ID: str = ""
    FIREBASE_WEB_API_KEY: str = ""

    # Rate Limiting
    RATE_LIMIT_REQUESTS_PER_MINUTE: int = 60

    @property
    def sqlalchemy_database_uri(self) -> str:
        """Pooled connection URI for application traffic."""
        return _normalize_postgres_url(self.DATABASE_URL, self.NEON_DATABASE_NAME)

    @property
    def sqlalchemy_migration_uri(self) -> str:
        """Direct (unpooled) connection URI for Alembic migrations."""
        base = self.DATABASE_URL_UNPOOLED or self.DATABASE_URL
        return _normalize_postgres_url(base, self.NEON_DATABASE_NAME)

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def max_upload_size_bytes(self) -> int:
        return self.MAX_UPLOAD_SIZE_MB * 1024 * 1024

    @property
    def jwt_secret(self) -> str:
        if self.JWT_SECRET_KEY:
            return self.JWT_SECRET_KEY
        if self.APP_ENV.lower() == "production":
            raise RuntimeError("JWT_SECRET_KEY must be set in production.")
        # Ephemeral dev fallback so local dev works without committing a hardcoded secret.
        return _DEV_EPHEMERAL_SECRET


_DEV_EPHEMERAL_SECRET = secrets.token_urlsafe(48)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
