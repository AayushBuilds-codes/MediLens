"""Medical history, chronological timeline, and Recharts health trend APIs."""

from __future__ import annotations

from datetime import date
from typing import Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.document import Document
from app.models.medical import MedicalHistory
from app.models.user import User


router = APIRouter(prefix="/history", tags=["Medical History & Trends"])


@router.get("")
def list_history(
    category: str | None = Query(default=None),
    search: str | None = Query(default=None),
    date_from: date | None = Query(default=None),
    date_to: date | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    filters = [MedicalHistory.user_id == current_user.id]
    if category:
        filters.append(MedicalHistory.category == category)
    if search:
        filters.append(MedicalHistory.parameter_name.ilike(f"%{search.strip()}%"))
    if date_from:
        filters.append(MedicalHistory.recorded_date >= date_from)
    if date_to:
        filters.append(MedicalHistory.recorded_date <= date_to)

    rows = (
        db.execute(
            select(MedicalHistory)
            .where(*filters)
            .order_by(MedicalHistory.recorded_date.desc().nulls_last(), MedicalHistory.created_at.desc())
            .limit(limit)
        )
        .scalars()
        .all()
    )
    return [
        {
            "id": str(r.id),
            "document_id": str(r.document_id) if r.document_id else None,
            "parameter_name": r.parameter_name,
            "category": r.category,
            "numeric_value": r.numeric_value,
            "raw_value": r.raw_value,
            "unit": r.unit,
            "reference_range": r.reference_range_text,
            "lab_name": r.lab_name,
            "validation_status": r.validation_status,
            "recorded_date": r.recorded_date.isoformat() if r.recorded_date else None,
        }
        for r in rows
    ]


@router.get("/timeline")
def get_timeline(
    category: str | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    filters = [Document.user_id == current_user.id]
    if category:
        filters.append(Document.category == category)
    docs = (
        db.execute(
            select(Document)
            .where(*filters)
            .order_by(Document.report_date.desc().nulls_last(), Document.created_at.desc())
        )
        .scalars()
        .all()
    )
    return [
        {
            "document_id": str(d.id),
            "filename": d.original_filename,
            "category": d.category,
            "lab_name": d.lab_name,
            "report_date": d.report_date.isoformat() if d.report_date else d.created_at.date().isoformat(),
            "processing_status": d.processing_status,
            "page_count": d.page_count,
        }
        for d in docs
    ]


@router.get("/trends")
def get_trends(
    parameter_name: str | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Group time-series measurements by parameter name (and unit) for accurate Recharts plotting."""
    filters = [
        MedicalHistory.user_id == current_user.id,
        MedicalHistory.numeric_value.is_not(None),
    ]
    if parameter_name:
        filters.append(MedicalHistory.parameter_name.ilike(parameter_name.strip()))

    rows = (
        db.execute(
            select(MedicalHistory, Document.original_filename)
            .outerjoin(Document, Document.id == MedicalHistory.document_id)
            .where(*filters)
            .order_by(MedicalHistory.recorded_date.asc().nulls_last(), MedicalHistory.created_at.asc())
        )
        .all()
    )

    series: dict[str, list[dict[str, Any]]] = {}
    for r, fname in rows:
        key = f"{r.parameter_name} ({r.unit or 'unitless'})"
        series.setdefault(key, []).append(
            {
                "date": r.recorded_date.isoformat() if r.recorded_date else r.created_at.date().isoformat(),
                "value": r.numeric_value,
                "unit": r.unit,
                "reference_range": r.reference_range_text,
                "validation_status": r.validation_status,
                "source_report": fname,
                "document_id": str(r.document_id) if r.document_id else None,
            }
        )

    return {"series": series}
