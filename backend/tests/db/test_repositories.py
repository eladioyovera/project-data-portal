"""Repositorios contra PostgreSQL real y contrato común con las implementaciones en memoria."""

from collections.abc import Callable
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncEngine

from app.modules.auditoria.repository import (
    AuditRepository,
    InMemoryAuditRepository,
    SqlAuditRepository,
)
from app.modules.auditoria.schemas import AuditAction, AuditFilters, NewAuditEvent
from app.modules.pipelines.repository import (
    InMemoryStatusCacheRepository,
    SqlStatusCacheRepository,
    StatusCacheRepository,
)
from app.modules.pipelines.schemas import StatusSnapshot, TrafficLight

pytestmark = pytest.mark.db

NOW = datetime(2026, 12, 6, 12, 0, tzinfo=UTC)


def event(user: str, action: AuditAction, **kw: object) -> NewAuditEvent:
    return NewAuditEvent(user_oid=user, user_email=f"{user}@example.org", action=action, **kw)


@pytest.fixture(params=["sql", "memoria"])
def audit_repository(request: pytest.FixtureRequest) -> AuditRepository:
    if request.param == "sql":
        return SqlAuditRepository(request.getfixturevalue("db_engine"))
    return InMemoryAuditRepository()


async def test_auditoria_insertar_y_buscar_con_filtros(audit_repository: AuditRepository):
    stored = await audit_repository.add(
        event(
            "u1",
            AuditAction.PIPELINE_RUN,
            resource_type="pipeline",
            resource_id="pl_a",
            details={"parameters": {"fecha": "2026-12-06"}},
            correlation_id="corr-1",
        )
    )
    assert stored.id > 0
    assert stored.details == {"parameters": {"fecha": "2026-12-06"}}
    await audit_repository.add(event("u2", AuditAction.AUTH_LOGIN))
    await audit_repository.add(event("u1", AuditAction.AUTH_LOGIN))

    items, total = await audit_repository.search(AuditFilters(), 0, 10)
    assert total == 3
    assert [i.user_oid for i in items] == ["u1", "u2", "u1"]  # más reciente primero

    items, total = await audit_repository.search(AuditFilters(user_oid="u1"), 0, 10)
    assert total == 2
    _, total = await audit_repository.search(AuditFilters(user_email="U2@Example.org"), 0, 10)
    assert total == 1  # RF-23: por correo, sin distinguir mayúsculas
    items, total = await audit_repository.search(AuditFilters(action=AuditAction.AUTH_LOGIN), 0, 1)
    assert (total, len(items)) == (2, 1)
    future = datetime.now(UTC) + timedelta(days=1)
    _, total = await audit_repository.search(AuditFilters(desde=future), 0, 10)
    assert total == 0


async def test_auditoria_inmutable_en_base_de_datos(db_engine: AsyncEngine):
    """ADR-0017, RNF-09: sin UPDATE; DELETE solo de eventos con más de 12 meses."""
    repo = SqlAuditRepository(db_engine)
    stored = await repo.add(event("u1", AuditAction.AUTH_LOGIN))

    with pytest.raises(DBAPIError, match="inmutable"):
        async with db_engine.begin() as conn:
            await conn.execute(
                text("UPDATE audit_event SET user_oid = 'otro' WHERE id = :id"), {"id": stored.id}
            )
    with pytest.raises(DBAPIError, match="menos de 12 meses"):
        async with db_engine.begin() as conn:
            await conn.execute(text("DELETE FROM audit_event WHERE id = :id"), {"id": stored.id})

    async with db_engine.begin() as conn:
        await conn.execute(
            text(
                "INSERT INTO audit_event (occurred_at, user_oid, action) "
                "VALUES (now() - interval '13 months', 'antiguo', 'auth.login')"
            )
        )
        deleted = await conn.execute(text("DELETE FROM audit_event WHERE user_oid = 'antiguo'"))
    assert deleted.rowcount == 1


def snapshot(pid: str, status: TrafficLight, **kw: object) -> StatusSnapshot:
    data: dict[str, object] = {
        "pipeline_id": pid,
        "pipeline_name": f"Pipeline {pid}",
        "source_name": "SGP",
        "status": status,
        "running": False,
        "last_success": NOW,
        "rows_loaded": 10,
        "last_error": None,
        "captured_at": NOW,
    }
    data.update(kw)
    return StatusSnapshot.model_validate(data)


@pytest.fixture(params=["sql", "memoria"])
def cache_repository(request: pytest.FixtureRequest) -> StatusCacheRepository:
    factories: dict[str, Callable[[], StatusCacheRepository]] = {
        "sql": lambda: SqlStatusCacheRepository(request.getfixturevalue("db_engine")),
        "memoria": InMemoryStatusCacheRepository,
    }
    return factories[request.param]()


async def test_cache_upsert_actualiza_y_lista(cache_repository: StatusCacheRepository):
    await cache_repository.upsert([snapshot("b", TrafficLight.OK), snapshot("a", TrafficLight.OK)])
    await cache_repository.upsert(
        [
            snapshot(
                "a", TrafficLight.ERROR, last_error="Copy: fallo", running=True, rows_loaded=None
            )
        ]
    )
    rows = await cache_repository.list_all()
    assert [r.pipeline_id for r in rows] == ["a", "b"]
    a = await cache_repository.get("a")
    assert a is not None and a.status is TrafficLight.ERROR and a.running and a.rows_loaded is None
    assert await cache_repository.get("no-existe") is None
    await cache_repository.upsert([])  # sin efecto
