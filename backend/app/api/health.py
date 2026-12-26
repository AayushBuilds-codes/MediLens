"""Health check endpoint verifying database and pgvector status without leaking secrets."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.database.session import get_db
from app.schemas.common import HealthResponse


router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse)
def health_check(db: Session = Depends(get_db)) -> HealthResponse:
    settings = get_settings()
    db_status = "disconnected"
    pgvector_enabled = False
    try:
        db.execute(text("SELECT 1"))
        db_status = "connected"
        ext = db.execute(
            text("SELECT installed_version FROM pg_available_extensions WHERE name = 'vector'")
        ).scalar()
        pgvector_enabled = ext is not None
    except Exception:
        db_status = "error"

    return HealthResponse(
        status="ok" if db_status == "connected" else "degraded",
        app=settings.APP_NAME,
        database=db_status,
        pgvector=pgvector_enabled,
    )
