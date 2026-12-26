"""Document and OCR Pydantic schemas."""

from __future__ import annotations

import uuid
from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class OCRResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    page_number: int
    raw_text: str
    blocks_json: list[dict[str, Any]]
    preprocessing_metadata: dict[str, Any]
    engine_used: str
    ocr_confidence: float | None
    status: str
    created_at: datetime


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    original_filename: str
    mime_type: str
    file_size_bytes: int
    sha256_hash: str
    page_count: int
    category: str
    lab_name: str | None
    report_date: date | None
    processing_status: str
    processing_error: str | None
    created_at: datetime
    updated_at: datetime


class DocumentDetailResponse(DocumentResponse):
    ocr_results: list[OCRResultResponse] = []


class DocumentListResponse(BaseModel):
    items: list[DocumentResponse]
    total: int
    page: int
    page_size: int
