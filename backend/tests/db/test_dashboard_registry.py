"""Registro de tableros en PostgreSQL: la migración 0002 siembra los dos tableros base."""

import pytest
from sqlalchemy.ext.asyncio import AsyncEngine

from app.modules.tableros.repository import SqlDashboardRepository
from tests.conftest import DASHBOARDS

pytestmark = pytest.mark.db


async def test_migracion_siembra_los_tableros_base(db_engine: AsyncEngine):
    records = await SqlDashboardRepository(db_engine).list_all()
    assert [r.id for r in records] == [d.id for d in DASHBOARDS]
    assert all(r.allowed_roles == d.allowed_roles for r, d in zip(records, DASHBOARDS, strict=True))
    assert [r.demo_report for r in records] == ["clasificacion", "resultados"]
