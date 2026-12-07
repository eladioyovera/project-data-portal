"""tableros: dashboard_registry con los dos tableros base

Módulo: tableros (RF-17, RF-18, RF-19; doc 05 §6, S-31, S-32).

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-06
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

ROLES = ["admin", "data_engineer", "analyst", "viewer"]


def upgrade() -> None:
    table = op.create_table(
        "dashboard_registry",
        sa.Column("id", sa.Text(), primary_key=True),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=False, server_default=""),
        sa.Column("platform", sa.Text(), nullable=False),
        sa.Column("external_id", sa.Text(), nullable=False),
        sa.Column("allowed_roles", postgresql.ARRAY(sa.Text()), nullable=False),
        sa.Column("demo_report", sa.Text()),
        sa.Column("position", sa.Integer(), nullable=False, server_default="0"),
        sa.CheckConstraint("platform in ('powerbi', 'databricks')", name="ck_dashboard_platform"),
    )
    # El identificador del informe de Power BI se configura en el piloto (H2); aquí, un marcador.
    op.bulk_insert(
        table,
        [
            {
                "id": "clasificacion-emprendimientos",
                "title": "Clasificación de emprendimientos",
                "description": "Emprendimientos por línea, tipo y nivel de avance, y su evolución "
                "mensual, por portafolio y región (RF-18)",
                "platform": "powerbi",
                "external_id": "pendiente-h2",
                "allowed_roles": ROLES,
                "demo_report": "clasificacion",
                "position": 1,
            },
            {
                "id": "resultados-portafolio",
                "title": "Línea base y salida por portafolio",
                "description": "Comparativa de variables clave entre línea base y salida, e "
                "indicadores de resultado (RF-19)",
                "platform": "powerbi",
                "external_id": "pendiente-h2",
                "allowed_roles": ROLES,
                "demo_report": "resultados",
                "position": 2,
            },
        ],
    )


def downgrade() -> None:
    op.drop_table("dashboard_registry")
