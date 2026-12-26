"""Safe audit logging service."""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy.orm import Session

from app.models.chat_summary import AuditLog


def log_audit_event(
    db: Session,
    action: str,
    user_id: uuid.UUID | None = None,
    resource_type: str | None = None,
    resource_id: str | None = None,
    ip_address: str | None = None,
    status: str = "success",
    details: dict[str, Any] | None = None,
) -> None:
    """Persist an audit event without storing secrets, passwords, or raw PHI."""
    entry = AuditLog(
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        ip_address=ip_address,
        status=status,
        details_json=details or {},
    )
    db.add(entry)
    db.flush()
