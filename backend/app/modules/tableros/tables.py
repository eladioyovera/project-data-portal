"""Registro de tableros (doc 05 §6, S-31)."""

from sqlalchemy import CheckConstraint, Column, Integer, Table, Text
from sqlalchemy.dialects.postgresql import ARRAY

from app.core.db import metadata

dashboard_registry = Table(
    "dashboard_registry",
    metadata,
    Column("id", Text, primary_key=True),
    Column("title", Text, nullable=False),
    Column("description", Text, nullable=False, server_default=""),
    Column("platform", Text, nullable=False),  # powerbi, databricks
    Column("external_id", Text, nullable=False),
    Column("allowed_roles", ARRAY(Text), nullable=False),
    Column("demo_report", Text),  # reporte de la vista de demostración (ADR-0010, ADR-0022)
    Column("position", Integer, nullable=False, server_default="0"),
    CheckConstraint("platform in ('powerbi', 'databricks')", name="ck_dashboard_platform"),
)
