"""Medical parameter extraction and longitudinal history models."""

from __future__ import annotations

import uuid
from datetime import date, datetime, timezone

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class MedicalParameter(Base):
    __tablename__ = "medical_parameters"
    __table_args__ = (
        Index("ix_medical_parameters_user_name", "user_id", "normalized_name"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    # Raw extracted values stored separately from normalized values.
    raw_test_name: Mapped[str] = mapped_column(String(255), nullable=False)
    raw_value: Mapped[str | None] = mapped_column(String(120), nullable=True)
    raw_unit: Mapped[str | None] = mapped_column(String(80), nullable=True)
    raw_reference_range: Mapped[str | None] = mapped_column(String(160), nullable=True)

    normalized_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    numeric_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    normalized_unit: Mapped[str | None] = mapped_column(String(80), nullable=True)
    ref_low: Mapped[float | None] = mapped_column(Float, nullable=True)
    ref_high: Mapped[float | None] = mapped_column(Float, nullable=True)

    validation_status: Mapped[str] = mapped_column(
        String(64), default="Requires Manual Verification", nullable=False
    )
    extraction_method: Mapped[str] = mapped_column(String(64), default="rule_based", nullable=False)
    extraction_confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    verification_status: Mapped[str] = mapped_column(String(40), default="unverified", nullable=False)
    is_manually_corrected: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    correction_history: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)

    source_page: Mapped[int | None] = mapped_column(Integer, nullable=True)
    source_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    source_bbox: Mapped[list | None] = mapped_column(JSONB, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False
    )

    document = relationship("Document", back_populates="parameters")


class MedicalHistory(Base):
    __tablename__ = "medical_history"
    __table_args__ = (
        Index("ix_medical_history_user_date", "user_id", "recorded_date"),
        Index("ix_medical_history_user_param", "user_id", "parameter_name"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    document_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("documents.id", ondelete="SET NULL"), nullable=True
    )
    parameter_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("medical_parameters.id", ondelete="SET NULL"), nullable=True
    )
    category: Mapped[str] = mapped_column(String(64), default="Other", nullable=False)
    parameter_name: Mapped[str] = mapped_column(String(255), nullable=False)
    numeric_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    raw_value: Mapped[str | None] = mapped_column(String(120), nullable=True)
    unit: Mapped[str | None] = mapped_column(String(80), nullable=True)
    reference_range_text: Mapped[str | None] = mapped_column(String(160), nullable=True)
    measurement_context: Mapped[str | None] = mapped_column(String(120), nullable=True)
    lab_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    validation_status: Mapped[str] = mapped_column(String(64), default="Unable to Determine", nullable=False)
    recorded_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)
