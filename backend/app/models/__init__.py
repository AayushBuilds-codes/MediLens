"""Export all SQLAlchemy models so Alembic autogenerate detects every table."""

from app.models.chat_summary import AuditLog, ChatHistory, ModelExperiment, ReportSummary
from app.models.document import Document, OCRResult
from app.models.intelligence import DocumentChunk
from app.models.medical import MedicalHistory, MedicalParameter
from app.models.user import User

__all__ = [
    "User",
    "Document",
    "OCRResult",
    "MedicalParameter",
    "MedicalHistory",
    "DocumentChunk",
    "ChatHistory",
    "ReportSummary",
    "ModelExperiment",
    "AuditLog",
]
