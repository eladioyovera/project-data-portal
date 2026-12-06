"""auditoria y pipelines: audit_event (inmutable) y pipeline_status_cache

Módulos: auditoria (RF-22, RF-23, ADR-0017), pipelines (RF-04, RNF-12, RNF-13, RNF-16).

Revision ID: 0001
Revises:
Create Date: 2026-12-06
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# RNF-09: retención mínima de 12 meses. Antes de ese plazo un evento no se puede borrar.
AUDIT_IMMUTABILITY = """
CREATE FUNCTION audit_event_inmutable() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'UPDATE' THEN
        RAISE EXCEPTION 'audit_event es inmutable: no se permite UPDATE (ADR-0017)';
    END IF;
    IF TG_OP = 'DELETE' AND OLD.occurred_at > now() - interval '12 months' THEN
        RAISE EXCEPTION 'audit_event: no se puede borrar un evento con menos de 12 meses (RNF-09)';
    END IF;
    RETURN OLD;
END;
$$
"""

# asyncpg no admite varias sentencias en un mismo execute: función y trigger por separado.
AUDIT_TRIGGER = """
CREATE TRIGGER audit_event_inmutable
BEFORE UPDATE OR DELETE ON audit_event
FOR EACH ROW EXECUTE FUNCTION audit_event_inmutable();
"""


def upgrade() -> None:
    op.create_table(
        "audit_event",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column(
            "occurred_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column("user_oid", sa.Text(), nullable=False),
        sa.Column("user_email", sa.Text()),
        sa.Column("action", sa.Text(), nullable=False),
        sa.Column("resource_type", sa.Text()),
        sa.Column("resource_id", sa.Text()),
        sa.Column("details", postgresql.JSONB()),
        sa.Column("correlation_id", sa.Text()),
        sa.PrimaryKeyConstraint("id", name="pk_audit_event"),
    )
    op.create_index("ix_audit_event_occurred_at", "audit_event", ["occurred_at"])
    op.create_index(
        "ix_audit_event_user_oid_occurred_at", "audit_event", ["user_oid", "occurred_at"]
    )
    op.create_index("ix_audit_event_action_occurred_at", "audit_event", ["action", "occurred_at"])
    op.execute(AUDIT_IMMUTABILITY)
    op.execute(AUDIT_TRIGGER)

    op.create_table(
        "pipeline_status_cache",
        sa.Column("pipeline_id", sa.Text(), nullable=False),
        sa.Column("pipeline_name", sa.Text(), nullable=False),
        sa.Column("source_name", sa.Text(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column("running", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("last_success", sa.DateTime(timezone=True)),
        sa.Column("rows_loaded", sa.BigInteger()),
        sa.Column("last_error", sa.Text()),
        sa.Column("captured_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("pipeline_id", name="pk_pipeline_status_cache"),
    )


def downgrade() -> None:
    op.drop_table("pipeline_status_cache")
    op.execute("DROP TRIGGER IF EXISTS audit_event_inmutable ON audit_event")
    op.execute("DROP FUNCTION IF EXISTS audit_event_inmutable()")
    op.drop_table("audit_event")
