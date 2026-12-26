"""Analysis APIs: extract structured parameters, retrieve, manually verify/correct, and compare."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.document import Document
from app.models.medical import MedicalHistory, MedicalParameter
from app.models.user import User
from app.schemas.analysis import (
    AnalysisResponse,
    CompareRequest,
    CompareResponse,
    ComparisonItem,
    MedicalParameterResponse,
    VerifyCorrectionRequest,
)
from app.services.audit import log_audit_event
from ml_engine.medical_ner.rule_based import extract_from_text_rule_based
from ml_engine.validation.normalizer import (
    convert_compatible_unit,
    normalize_unit,
    parse_numeric_value,
    parse_reference_range,
)
from ml_engine.validation.validator import validate_against_reference_range


router = APIRouter(prefix="/analysis", tags=["Analysis & Explainability"])


def _client_ip(request: Request) -> str | None:
    return request.client.host if request.client else None


def _get_owned_doc_with_ocr(db: Session, document_id: uuid.UUID, user_id: uuid.UUID) -> Document:
    stmt = (
        select(Document)
        .options(selectinload(Document.ocr_results), selectinload(Document.parameters))
        .where(Document.id == document_id, Document.user_id == user_id)
        .execution_options(populate_existing=True)
    )
    doc = db.execute(stmt).scalar_one_or_none()
    if doc is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")
    return doc


@router.post("/extract/{document_id}", response_model=AnalysisResponse)
def run_extraction(
    document_id: uuid.UUID,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AnalysisResponse:
    """Run Week 2 structured medical parameter extraction on a document's OCR output."""
    doc = _get_owned_doc_with_ocr(db, document_id, current_user.id)
    if not doc.ocr_results:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No OCR results found. Run /api/documents/{id}/analyze first.",
        )

    # Clear prior extracted parameters & history entries for idempotent re-extraction
    for old in list(doc.parameters):
        db.delete(old)
    old_history = db.execute(
        select(MedicalHistory).where(
            MedicalHistory.document_id == doc.id,
            MedicalHistory.user_id == current_user.id,
        )
    ).scalars().all()
    for h in old_history:
        db.delete(h)
    db.flush()

    extracted_date = doc.report_date
    extracted_lab = doc.lab_name

    created_params: list[MedicalParameter] = []
    for ocr_page in sorted(doc.ocr_results, key=lambda p: p.page_number):
        out = extract_from_text_rule_based(
            ocr_page.raw_text,
            page_number=ocr_page.page_number,
            blocks=ocr_page.blocks_json,
        )
        if extracted_date is None and out.report_date is not None:
            extracted_date = out.report_date
        if extracted_lab is None and out.lab_name is not None:
            extracted_lab = out.lab_name

        for ent in out.entities:
            param = MedicalParameter(
                document_id=doc.id,
                user_id=current_user.id,
                raw_test_name=ent.raw_test_name,
                raw_value=ent.raw_value,
                raw_unit=ent.raw_unit,
                raw_reference_range=ent.raw_reference_range,
                normalized_name=ent.normalized_name,
                numeric_value=ent.numeric_value,
                normalized_unit=ent.normalized_unit,
                ref_low=ent.ref_low,
                ref_high=ent.ref_high,
                validation_status=ent.validation_status,
                extraction_method=ent.extraction_method,
                extraction_confidence=ent.extraction_confidence,
                verification_status=ent.verification_status,
                is_manually_corrected=False,
                correction_history=[],
                source_page=ent.source_page,
                source_text=ent.source_text,
                source_bbox=ent.source_bbox,
            )
            db.add(param)
            db.flush()
            created_params.append(param)

            hist = MedicalHistory(
                user_id=current_user.id,
                document_id=doc.id,
                parameter_id=param.id,
                category=doc.category,
                parameter_name=ent.normalized_name,
                numeric_value=ent.numeric_value,
                raw_value=ent.raw_value,
                unit=ent.normalized_unit,
                reference_range_text=ent.raw_reference_range,
                lab_name=extracted_lab,
                validation_status=ent.validation_status,
                recorded_date=extracted_date or doc.created_at.date(),
            )
            db.add(hist)

    doc.report_date = extracted_date
    doc.lab_name = extracted_lab
    doc.processing_status = "analyzed"

    log_audit_event(
        db,
        action="analysis.extract",
        user_id=current_user.id,
        resource_type="document",
        resource_id=str(doc.id),
        ip_address=_client_ip(request),
        details={"extracted_count": len(created_params), "method": "rule_based"},
    )
    db.commit()

    refreshed = _get_owned_doc_with_ocr(db, document_id, current_user.id)
    return AnalysisResponse(
        document_id=refreshed.id,
        category=refreshed.category,
        lab_name=refreshed.lab_name,
        report_date=refreshed.report_date,
        processing_status=refreshed.processing_status,
        parameters=[MedicalParameterResponse.model_validate(p) for p in refreshed.parameters],
    )


@router.get("/{document_id}", response_model=AnalysisResponse)
def get_analysis(
    document_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AnalysisResponse:
    doc = _get_owned_doc_with_ocr(db, document_id, current_user.id)
    return AnalysisResponse(
        document_id=doc.id,
        category=doc.category,
        lab_name=doc.lab_name,
        report_date=doc.report_date,
        processing_status=doc.processing_status,
        parameters=[MedicalParameterResponse.model_validate(p) for p in doc.parameters],
    )


@router.post("/verify", response_model=MedicalParameterResponse)
def verify_or_correct_parameter(
    payload: VerifyCorrectionRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MedicalParameter:
    """Allow manual correction & verification while preserving correction history."""
    param = db.execute(
        select(MedicalParameter).where(
            MedicalParameter.id == payload.parameter_id,
            MedicalParameter.user_id == current_user.id,
        )
    ).scalar_one_or_none()
    if param is None:
        raise HTTPException(status_code=404, detail="Medical parameter not found.")

    before = {
        "raw_value": param.raw_value,
        "normalized_unit": param.normalized_unit,
        "raw_reference_range": param.raw_reference_range,
        "verification_status": param.verification_status,
    }

    changed = False
    if payload.corrected_value is not None:
        param.raw_value = payload.corrected_value
        param.numeric_value = parse_numeric_value(payload.corrected_value)
        changed = True
    if payload.corrected_unit is not None:
        param.raw_unit = payload.corrected_unit
        param.normalized_unit = normalize_unit(payload.corrected_unit)
        changed = True
    if payload.corrected_reference_range is not None:
        param.raw_reference_range = payload.corrected_reference_range
        param.ref_low, param.ref_high = parse_reference_range(payload.corrected_reference_range)
        changed = True

    param.validation_status = validate_against_reference_range(
        numeric_value=param.numeric_value,
        ref_low=param.ref_low,
        ref_high=param.ref_high,
        extraction_confidence=1.0 if payload.verification_status == "verified" else param.extraction_confidence,
    )
    param.verification_status = payload.verification_status
    if changed:
        param.is_manually_corrected = True

    history = list(param.correction_history or [])
    history.append(
        {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "before": before,
            "after": {
                "raw_value": param.raw_value,
                "normalized_unit": param.normalized_unit,
                "raw_reference_range": param.raw_reference_range,
                "verification_status": param.verification_status,
            },
            "reason": payload.reason,
        }
    )
    param.correction_history = history

    # Sync corresponding medical_history row if present
    hist_row = db.execute(
        select(MedicalHistory).where(
            MedicalHistory.parameter_id == param.id,
            MedicalHistory.user_id == current_user.id,
        )
    ).scalar_one_or_none()
    if hist_row is not None:
        hist_row.numeric_value = param.numeric_value
        hist_row.raw_value = param.raw_value
        hist_row.unit = param.normalized_unit
        hist_row.reference_range_text = param.raw_reference_range
        hist_row.validation_status = param.validation_status

    log_audit_event(
        db,
        action="analysis.verify_parameter",
        user_id=current_user.id,
        resource_type="medical_parameter",
        resource_id=str(param.id),
        ip_address=_client_ip(request),
        details={"status": payload.verification_status, "corrected": changed},
    )
    db.commit()
    db.refresh(param)
    return param


@router.post("/compare", response_model=CompareResponse)
def compare_documents(
    payload: CompareRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CompareResponse:
    """Compare compatible parameters across multiple user-owned reports."""
    docs = (
        db.execute(
            select(Document)
            .options(selectinload(Document.parameters))
            .where(Document.id.in_(payload.document_ids), Document.user_id == current_user.id)
        )
        .scalars()
        .all()
    )
    if len(docs) < 2:
        raise HTTPException(status_code=404, detail="At least two owned documents are required for comparison.")

    by_param: dict[str, list[dict]] = {}
    for doc in sorted(docs, key=lambda d: (d.report_date or d.created_at.date())):
        doc_date = (doc.report_date or doc.created_at.date()).isoformat()
        for p in doc.parameters:
            name = p.normalized_name or p.raw_test_name
            by_param.setdefault(name, []).append(
                {
                    "document_id": str(doc.id),
                    "filename": doc.original_filename,
                    "report_date": doc_date,
                    "numeric_value": p.numeric_value,
                    "raw_value": p.raw_value,
                    "unit": p.normalized_unit,
                    "reference_range": p.raw_reference_range,
                    "validation_status": p.validation_status,
                }
            )

    comparisons: list[ComparisonItem] = []
    for name, entries in sorted(by_param.items()):
        if len(entries) < 2:
            continue
        target_unit = entries[0]["unit"]
        compatible = True
        reason: str | None = None
        converted_entries = []
        for entry in entries:
            if entry["unit"] == target_unit:
                converted_entries.append(entry)
            else:
                conv = convert_compatible_unit(name, entry["numeric_value"], entry["unit"], target_unit)
                if conv is None:
                    compatible = False
                    reason = f"Incompatible units: {entry['unit']} vs {target_unit}"
                    converted_entries.append(entry)
                else:
                    copy = dict(entry)
                    copy["converted_value"] = conv
                    copy["converted_unit"] = target_unit
                    converted_entries.append(copy)

        comparisons.append(
            ComparisonItem(
                parameter_name=name,
                unit=target_unit,
                compatible=compatible,
                incompatibility_reason=reason,
                values=converted_entries,
            )
        )

    return CompareResponse(document_ids=[d.id for d in docs], comparisons=comparisons)
