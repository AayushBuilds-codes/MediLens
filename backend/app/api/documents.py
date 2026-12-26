"""Medical document upload, listing, detail, OCR analysis, and safe deletion endpoints."""

from __future__ import annotations

import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, Query, Request, UploadFile, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.document import Document, OCRResult
from app.models.user import User
from app.schemas.common import MessageResponse
from app.schemas.document import DocumentDetailResponse, DocumentListResponse, DocumentResponse
from app.services.audit import log_audit_event
from app.services.classifier import classify_report_text
from app.services.storage import PrivateLocalStorage, compute_sha256
from ml_engine.ocr.engine import process_document


router = APIRouter(prefix="/documents", tags=["Documents"])
storage = PrivateLocalStorage()


def _client_ip(request: Request) -> str | None:
    return request.client.host if request.client else None


def _get_owned_document(db: Session, document_id: uuid.UUID, user_id: uuid.UUID) -> Document:
    stmt = (
        select(Document)
        .options(selectinload(Document.ocr_results))
        .where(Document.id == document_id, Document.user_id == user_id)
        .execution_options(populate_existing=True)
    )
    doc = db.execute(stmt).scalar_one_or_none()
    if doc is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found.",
        )
    return doc


@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    request: Request,
    file: UploadFile = File(...),
    category: str | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Document:
    if not file.filename:
        raise HTTPException(status_code=400, detail="Missing filename.")

    data = await file.read()
    sha256_hash = compute_sha256(data)

    # Duplicate detection scoped strictly to the current user
    dup = db.execute(
        select(Document).where(
            Document.user_id == current_user.id,
            Document.sha256_hash == sha256_hash,
        )
    ).scalar_one_or_none()
    if dup is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Duplicate document detected (already uploaded as '{dup.original_filename}').",
        )

    safe_original_name = Path(file.filename).name[:255]
    rel_path, mime_type = storage.save_upload(str(current_user.id), safe_original_name, data)

    initial_category = category or classify_report_text("", filename=safe_original_name)
    doc = Document(
        user_id=current_user.id,
        original_filename=safe_original_name,
        stored_path=rel_path,
        storage_backend="local",
        mime_type=mime_type,
        file_size_bytes=len(data),
        sha256_hash=sha256_hash,
        page_count=1,
        category=initial_category,
        processing_status="uploaded",
    )
    db.add(doc)
    db.flush()

    log_audit_event(
        db,
        action="document.upload",
        user_id=current_user.id,
        resource_type="document",
        resource_id=str(doc.id),
        ip_address=_client_ip(request),
        details={"mime_type": mime_type, "size_bytes": len(data)},
    )
    db.commit()
    db.refresh(doc)
    return doc


@router.get("", response_model=DocumentListResponse)
def list_documents(
    category: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DocumentListResponse:
    filters = [Document.user_id == current_user.id]
    if category:
        filters.append(Document.category == category)

    total = db.execute(select(func.count(Document.id)).where(*filters)).scalar_one()
    items = (
        db.execute(
            select(Document)
            .where(*filters)
            .order_by(Document.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        .scalars()
        .all()
    )
    return DocumentListResponse(items=list(items), total=total, page=page, page_size=page_size)


@router.get("/{document_id}", response_model=DocumentDetailResponse)
def get_document(
    document_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Document:
    return _get_owned_document(db, document_id, current_user.id)


@router.post("/{document_id}/analyze", response_model=DocumentDetailResponse)
def analyze_document(
    document_id: uuid.UUID,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Document:
    """Run Week 1 preprocessing & OCR pipeline and store structured page results in Neon."""
    doc = _get_owned_document(db, document_id, current_user.id)
    file_path = storage.resolve_path(doc.stored_path)
    if not file_path.exists():
        doc.processing_status = "failed"
        doc.processing_error = "Stored document file could not be found."
        db.commit()
        raise HTTPException(status_code=404, detail="Stored file not found.")

    doc.processing_status = "processing"
    doc.processing_error = None
    db.flush()

    try:
        pages = process_document(file_path, doc.mime_type)

        # Clear any previous OCR results for idempotent re-analysis
        for existing in list(doc.ocr_results):
            db.delete(existing)
        db.flush()

        combined_text_parts: list[str] = []
        any_unavailable = False
        for page_res in pages:
            ocr_row = OCRResult(
                document_id=doc.id,
                page_number=page_res.page_number,
                raw_text=page_res.raw_text,
                blocks_json=[b.to_dict() for b in page_res.blocks],
                preprocessing_metadata=page_res.preprocessing_metadata,
                engine_used=page_res.engine_used,
                ocr_confidence=page_res.ocr_confidence,
                status=page_res.status,
            )
            db.add(ocr_row)
            if page_res.raw_text:
                combined_text_parts.append(page_res.raw_text)
            if page_res.status == "ocr_engine_unavailable":
                any_unavailable = True

        doc.page_count = max(1, len(pages))
        combined_text = "\n".join(combined_text_parts)
        if combined_text.strip() and doc.category == "Other":
            doc.category = classify_report_text(combined_text, filename=doc.original_filename)

        doc.processing_status = "ocr_engine_unavailable" if (any_unavailable and not combined_text.strip()) else "ocr_completed"

        log_audit_event(
            db,
            action="document.analyze_ocr",
            user_id=current_user.id,
            resource_type="document",
            resource_id=str(doc.id),
            ip_address=_client_ip(request),
            details={"pages": doc.page_count, "status": doc.processing_status},
        )
        db.commit()
    except Exception as exc:
        db.rollback()
        doc = _get_owned_document(db, document_id, current_user.id)
        doc.processing_status = "failed"
        doc.processing_error = f"{type(exc).__name__}: {exc}"
        db.commit()
        raise HTTPException(status_code=500, detail="OCR processing failed.")

    return _get_owned_document(db, document_id, current_user.id)


@router.delete("/{document_id}", response_model=MessageResponse)
def delete_document(
    document_id: uuid.UUID,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MessageResponse:
    doc = _get_owned_document(db, document_id, current_user.id)
    stored_path = doc.stored_path

    log_audit_event(
        db,
        action="document.delete",
        user_id=current_user.id,
        resource_type="document",
        resource_id=str(doc.id),
        ip_address=_client_ip(request),
    )
    db.delete(doc)
    db.commit()

    storage.delete_file(stored_path)
    return MessageResponse(message="Document deleted successfully.")
