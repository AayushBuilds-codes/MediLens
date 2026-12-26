"""Pydantic schemas for Week 2 extraction, explainability, verification, and comparison."""

from __future__ import annotations

import uuid
from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class MedicalParameterResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    document_id: uuid.UUID
    raw_test_name: str
    raw_value: str | None
    raw_unit: str | None
    raw_reference_range: str | None
    normalized_name: str | None
    numeric_value: float | None
    normalized_unit: str | None
    ref_low: float | None
    ref_high: float | None
    validation_status: str
    extraction_method: str
    extraction_confidence: float | None
    verification_status: str
    is_manually_corrected: bool
    correction_history: list[dict[str, Any]]
    source_page: int | None
    source_text: str | None
    source_bbox: list[float] | None
    created_at: datetime
    updated_at: datetime


class AnalysisResponse(BaseModel):
    document_id: uuid.UUID
    category: str
    lab_name: str | None
    report_date: date | None
    processing_status: str
    parameters: list[MedicalParameterResponse]
    disclaimer: str = (
        "Confidence scores reflect extraction heuristics, not medical certainty. "
        "Validation statuses compare against the original report's printed reference range and are not diagnoses."
    )


class VerifyCorrectionRequest(BaseModel):
    parameter_id: uuid.UUID
    corrected_value: str | None = Field(default=None, max_length=120)
    corrected_unit: str | None = Field(default=None, max_length=80)
    corrected_reference_range: str | None = Field(default=None, max_length=160)
    verification_status: str = Field(default="verified", pattern="^(verified|requires_review|rejected)$")
    reason: str | None = Field(default=None, max_length=300)


class CompareRequest(BaseModel):
    document_ids: list[uuid.UUID] = Field(..., min_length=2, max_length=10)


class ComparisonItem(BaseModel):
    parameter_name: str
    unit: str | None
    compatible: bool
    incompatibility_reason: str | None = None
    values: list[dict[str, Any]]


class CompareResponse(BaseModel):
    document_ids: list[uuid.UUID]
    comparisons: list[ComparisonItem]
