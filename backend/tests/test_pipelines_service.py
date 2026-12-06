"""Servicio de pipelines contra el adaptador Mock: caché, degradación y auditoría fail-closed."""

from datetime import UTC, datetime, timedelta

import pytest

from app.core.auth import Principal, Role
from app.core.config import Settings
from app.core.errors import NotFoundError
from app.core.pagination import PageParams
from app.integrations.pipelines.mock import MockPipelineClient
from app.modules.auditoria import (
    AuditAction,
    AuditLogger,
    AuditUnavailableError,
    InMemoryAuditRepository,
)
from app.modules.pipelines.repository import InMemoryStatusCacheRepository
from app.modules.pipelines.schemas import TrafficLight
from app.modules.pipelines.service import PipelineService

ADMIN = Principal("oid-admin", "Admin", "a@example.org", frozenset({Role.ADMIN}))


class Clock:
    def __init__(self) -> None:
        self.now = datetime.now(UTC)

    def __call__(self) -> datetime:
        return self.now


def make(
    cache: InMemoryStatusCacheRepository | None = None, clock: Clock | None = None
) -> tuple[PipelineService, MockPipelineClient, InMemoryStatusCacheRepository, Clock]:
    clock = clock or Clock()
    settings = Settings(_env_file=None, pipeline_status_refresh_seconds=30)
    client = MockPipelineClient(run_duration_seconds=0, clock=clock)
    cache = cache if cache is not None else InMemoryStatusCacheRepository()
    return PipelineService(client, cache, settings, clock=clock), client, cache, clock


async def test_lista_llena_la_cache_y_muestra_los_tres_colores():
    service, _, cache, _ = make()
    items = await service.list_status()
    assert len(cache.rows) == len(items) == 5
    colors = {i.id: i.status for i in items}
    assert colors["pl_sgp_usuarios"] is TrafficLight.OK
    assert colors["pl_drive_emprendimientos"] is TrafficLight.ERROR
    assert colors["pl_excel_linea_base"] is TrafficLight.WARNING
    assert not any(i.stale for i in items)


async def test_captura_vieja_se_marca_stale():
    service, _, _, clock = make()
    await service.list_status()
    clock.now += timedelta(minutes=5)
    assert all(i.stale for i in await service.list_status())


async def test_base_caida_degrada_a_estado_en_vivo():
    """RNF-16."""
    service, _, _, _ = make(cache=InMemoryStatusCacheRepository(fail=True))
    items = await service.list_status()
    assert len(items) == 5


async def test_historial_paginado():
    service, _, _, _ = make()
    page = await service.runs("pl_sgp_usuarios", PageParams(page=2, page_size=4))
    assert page.total == 10 and len(page.items) == 4 and page.page == 2


async def test_lanzar_audita_antes_y_actualiza_la_cache():
    service, client, cache, _ = make()
    audit_repo = InMemoryAuditRepository()
    run = await service.trigger(
        ADMIN, "pl_sgp_usuarios", {"fecha": "2026-12-06"}, AuditLogger(audit_repo)
    )
    [event] = audit_repo.events
    assert event.action is AuditAction.PIPELINE_RUN
    assert event.resource_id == "pl_sgp_usuarios"
    assert event.details == {"parameters": {"fecha": "2026-12-06"}}
    assert (await client.get_runs("pl_sgp_usuarios", 1))[0].run_id == run.run_id
    assert "pl_sgp_usuarios" in cache.rows


async def test_si_la_auditoria_falla_no_se_lanza():
    """ADR-0017: fail-closed."""
    service, client, _, _ = make()
    before = len(await client.get_runs("pl_sgp_usuarios", 100))
    with pytest.raises(AuditUnavailableError):
        await service.trigger(
            ADMIN, "pl_sgp_usuarios", {}, AuditLogger(InMemoryAuditRepository(fail=True))
        )
    assert len(await client.get_runs("pl_sgp_usuarios", 100)) == before


async def test_pipeline_inexistente_no_genera_auditoria():
    service, _, _, _ = make()
    audit_repo = InMemoryAuditRepository()
    with pytest.raises(NotFoundError):
        await service.trigger(ADMIN, "no-existe", {}, AuditLogger(audit_repo))
    assert audit_repo.events == []
