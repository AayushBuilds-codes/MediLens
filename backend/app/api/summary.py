"""Doctor Visit Summary PDF generation & download endpoints."""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.core.config import get_settings
from app.database.session import get_db
from app.models.chat_summary import ReportSummary
from app.models.document import Document
from app.models.user import User
from app.services.audit import log_audit_event
from app.services.pdf_summary import generate_doctor_summary_pdf


router = APIRouter(prefix="/summary", tags=["Doctor Visit Summary"])


class SummaryGenerateRequest(BaseModel):
    title: str = Field(default="Doctor Visit Summary", min_length=2, max_length=200)
    document_ids: list[uuid.UUID] = Field(..., min_length=1, max_length=20)
    language: str = Field(default="en", pattern="^(en|hi)$")


@router.post("/generate")
def generate_summary(
    payload: SummaryGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    docs = (
        db.execute(
            select(Document)
            .options(selectinload(Document.parameters))
            .where(Document.id.in_(payload.document_ids), Document.user_id == current_user.id)
            .order_by(Document.report_date.asc().nulls_last(), Document.created_at.asc())
        )
        .scalars()
        .all()
    )
    if not docs:
        raise HTTPException(status_code=404, detail="No matching owned documents found.")

    doc_entries: list[dict[str, Any]] = []
    unverified_items: list[dict[str, Any]] = []

    for d in docs:
        params_list = []
        for p in d.parameters:
            entry = {
                "name": p.normalized_name or p.raw_test_name,
                "value": p.raw_value,
                "unit": p.normalized_unit,
                "reference_range": p.raw_reference_range,
                "validation_status": p.validation_status,
                "verification_status": p.verification_status,
            }
            params_list.append(entry)
            if p.verification_status != "verified":
                unverified_items.append({**entry, "filename": d.original_filename})

        doc_entries.append(
            {
                "document_id": str(d.id),
                "filename": d.original_filename,
                "category": d.category,
                "lab_name": d.lab_name,
                "report_date": d.report_date.isoformat() if d.report_date else None,
                "parameters": params_list,
            }
        )

    disclaimer = (
        "AI-generated informational summary. Not a medical diagnosis, prescription, or treatment plan."
    )
    rel_pdf_path = generate_doctor_summary_pdf(
        user_id=str(current_user.id),
        title=payload.title,
        documents=doc_entries,
        unverified_items=unverified_items,
        disclaimer=disclaimer,
    )

    summary = ReportSummary(
        user_id=current_user.id,
        title=payload.title,
        language=payload.language,
        document_ids=[str(d.id) for d in docs],
        summary_payload={"documents": doc_entries, "unverified_count": len(unverified_items)},
        pdf_stored_path=rel_pdf_path,
        disclaimer_text=disclaimer,
    )
    db.add(summary)
    db.flush()
    log_audit_event(
        db,
        action="summary.generate",
        user_id=current_user.id,
        resource_type="report_summary",
        resource_id=str(summary.id),
        details={"document_count": len(docs)},
    )
    db.commit()
    db.refresh(summary)

    return {
        "id": str(summary.id),
        "title": summary.title,
        "language": summary.language,
        "document_count": len(docs),
        "unverified_count": len(unverified_items),
        "disclaimer": disclaimer,
        "created_at": summary.created_at.isoformat(),
    }


@router.get("")
def list_summaries(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    rows = (
        db.execute(
            select(ReportSummary)
            .where(ReportSummary.user_id == current_user.id)
            .order_by(ReportSummary.created_at.desc())
        )
        .scalars()
        .all()
    )
    return [
        {
            "id": str(r.id),
            "title": r.title,
            "language": r.language,
            "document_count": len(r.document_ids or []),
            "unverified_count": r.summary_payload.get("unverified_count", 0),
            "disclaimer": r.disclaimer_text,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]


@router.get("/{summary_id}/download")
def download_summary(
    summary_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    summary = db.execute(
        select(ReportSummary).where(
            ReportSummary.id == summary_id,
            ReportSummary.user_id == current_user.id,
        )
    ).scalar_one_or_none()
    if summary is None or not summary.pdf_stored_path:
        raise HTTPException(status_code=404, detail="Summary PDF not found.")

    settings = get_settings()
    base_dir = Path(settings.LOCAL_STORAGE_PATH).resolve()
    full_path = (base_dir / summary.pdf_stored_path).resolve()
    if not str(full_path).startswith(str(base_dir / "summaries")) or not full_path.exists():
        raise HTTPException(status_code=404, detail="Summary file is unavailable.")

    return FileResponse(
        path=str(full_path),
        media_type="application/pdf",
        filename=f"medilens_summary_{summary_id}.pdf",
    )
