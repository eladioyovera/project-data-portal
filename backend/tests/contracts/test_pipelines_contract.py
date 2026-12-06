"""Contrato de PipelineClient (RNF-19, RF-04 a RF-07).

Se ejecuta contra el Mock en CI. Para ejecutarlo contra la implementación real,
añadir su fábrica a IMPLEMENTATIONS en un entorno con credenciales de prueba (fase 2).
"""

from collections.abc import Callable
from datetime import UTC, datetime, timedelta

import pytest

from app.core.errors import NotFoundError
from app.integrations.pipelines.mock import MockPipelineClient
from app.integrations.pipelines.port import PipelineClient, RunStatus


class FakeClock:
    def __init__(self) -> None:
        self.now = datetime(2026, 12, 6, 12, 0, tzinfo=UTC)

    def __call__(self) -> datetime:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += timedelta(seconds=seconds)


IMPLEMENTATIONS: dict[str, Callable[[FakeClock], PipelineClient]] = {
    "mock": lambda clock: MockPipelineClient(run_duration_seconds=10, clock=clock),
}


@pytest.fixture
def clock() -> FakeClock:
    return FakeClock()


@pytest.fixture(params=list(IMPLEMENTATIONS))
def client(request: pytest.FixtureRequest, clock: FakeClock) -> PipelineClient:
    return IMPLEMENTATIONS[request.param](clock)


async def test_lista_pipelines_con_fuente(client: PipelineClient):
    pipelines = await client.list_pipelines()
    assert pipelines
    assert all(p.id and p.source for p in pipelines)


async def test_historial_ordenado_mas_reciente_primero(client: PipelineClient):
    pipeline = (await client.list_pipelines())[0]
    runs = await client.get_runs(pipeline.id, limit=5)
    assert 0 < len(runs) <= 5
    assert runs == sorted(runs, key=lambda r: r.started_at, reverse=True)


async def test_ejecucion_lanzada_avanza_hasta_terminar(client: PipelineClient, clock: FakeClock):
    run = await client.trigger("pl_sgp_usuarios", {"fecha": "2026-12-06"})
    assert run.status is RunStatus.QUEUED
    assert run.parameters == {"fecha": "2026-12-06"}

    clock.advance(5)
    assert (await client.get_run("pl_sgp_usuarios", run.run_id)).status is RunStatus.IN_PROGRESS

    clock.advance(10)
    final = await client.get_run("pl_sgp_usuarios", run.run_id)
    assert final.status is RunStatus.SUCCEEDED
    assert final.ended_at is not None and final.rows_loaded is not None
    assert (await client.get_runs("pl_sgp_usuarios", limit=1))[0].run_id == run.run_id


async def test_ejecucion_fallida_informa_actividad_y_mensaje(
    client: PipelineClient, clock: FakeClock
):
    """RF-07."""
    run = await client.trigger("pl_drive_emprendimientos")
    clock.advance(60)
    final = await client.get_run("pl_drive_emprendimientos", run.run_id)
    assert final.status is RunStatus.FAILED
    assert final.error is not None and final.error.activity and final.error.message


async def test_pipeline_inexistente(client: PipelineClient):
    with pytest.raises(NotFoundError):
        await client.get_pipeline("no-existe")
    with pytest.raises(NotFoundError):
        await client.trigger("no-existe")
    with pytest.raises(NotFoundError):
        await client.get_run("pl_sgp_usuarios", "no-existe")


async def test_ping(client: PipelineClient):
    assert await client.ping() is True
