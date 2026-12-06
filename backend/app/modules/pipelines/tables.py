"""Tabla del módulo `pipelines`: caché de estado (doc 05 §6, RNF-12, RNF-13, RNF-16, ADR-0016)."""

from sqlalchemy import BigInteger, Boolean, Column, DateTime, Table, Text

from app.core.db import metadata

pipeline_status_cache = Table(
    "pipeline_status_cache",
    metadata,
    Column("pipeline_id", Text, primary_key=True),
    Column("pipeline_name", Text, nullable=False),
    Column("source_name", Text, nullable=False),
    Column("status", Text, nullable=False),  # ok, warning, error, unknown
    Column("running", Boolean, nullable=False, server_default="false"),
    Column("last_success", DateTime(timezone=True)),
    Column("rows_loaded", BigInteger),
    Column("last_error", Text),
    Column("captured_at", DateTime(timezone=True), nullable=False),
)
