"""Tabla del módulo `auditoria` (doc 05 §6, ADR-0016, ADR-0017)."""

from sqlalchemy import BigInteger, Column, DateTime, Index, Table, Text, func
from sqlalchemy.dialects.postgresql import JSONB

from app.core.db import metadata

audit_event = Table(
    "audit_event",
    metadata,
    Column("id", BigInteger, primary_key=True, autoincrement=True),
    Column("occurred_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
    Column("user_oid", Text, nullable=False),
    Column("user_email", Text),
    Column("action", Text, nullable=False),
    Column("resource_type", Text),
    Column("resource_id", Text),
    Column("details", JSONB),
    Column("correlation_id", Text),
    Index("ix_audit_event_occurred_at", "occurred_at"),
    Index("ix_audit_event_user_oid_occurred_at", "user_oid", "occurred_at"),
    Index("ix_audit_event_action_occurred_at", "action", "occurred_at"),
)
