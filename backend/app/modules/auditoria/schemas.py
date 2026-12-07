from datetime import datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel


class AuditAction(StrEnum):
    """Acciones auditadas (doc 06 §4)."""

    AUTH_LOGIN = "auth.login"
    PIPELINE_RUN = "pipeline.run"
    DATA_VIEW_SENSITIVE = "data.view_sensitive"
    REPORT_EXPORT = "report.export"
    ADMIN_CONNECTION_UPDATE = "admin.connection_update"
    QUALITY_DUPLICATE_DECISION = "quality.duplicate_decision"


class NewAuditEvent(BaseModel):
    user_oid: str
    user_email: str | None
    action: AuditAction
    resource_type: str | None = None
    resource_id: str | None = None
    details: dict[str, Any] | None = None
    correlation_id: str | None = None


class AuditEvent(NewAuditEvent):
    id: int
    occurred_at: datetime


class AuditFilters(BaseModel):
    user_oid: str | None = None
    user_email: str | None = None  # exacto, sin distinguir mayúsculas
    action: AuditAction | None = None
    desde: datetime | None = None
    hasta: datetime | None = None
