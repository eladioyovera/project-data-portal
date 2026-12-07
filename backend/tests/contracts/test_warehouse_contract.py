"""Contrato de WarehouseClient (RNF-19, ADR-0009)."""

from collections.abc import Callable

import pytest

from app.core.errors import AppError, ExternalPlatformError
from app.integrations.warehouse.mock import MockWarehouseClient
from app.integrations.warehouse.port import WarehouseClient

IMPLEMENTATIONS: dict[str, Callable[[], WarehouseClient]] = {
    "mock": lambda: MockWarehouseClient(""),
}


@pytest.fixture(params=list(IMPLEMENTATIONS))
def client(request: pytest.FixtureRequest) -> WarehouseClient:
    return IMPLEMENTATIONS[request.param]()


async def test_consulta_con_parametros_nombrados(client: WarehouseClient):
    rows = await client.query("select $valor::integer as valor, 'ok' as estado", {"valor": 7})
    assert rows == [{"valor": 7, "estado": "ok"}]


async def test_solo_lectura(client: WarehouseClient):
    with pytest.raises(AppError):
        await client.query("create table t (x int)")


async def test_ping(client: WarehouseClient):
    assert await client.ping() is True


async def test_mock_sin_archivo_duckdb_falla_con_error_de_plataforma(tmp_path):
    client = MockWarehouseClient(str(tmp_path / "no-existe.duckdb"))
    with pytest.raises(ExternalPlatformError):
        await client.query("select 1")
    assert await client.ping() is False


async def test_tabla_inexistente_es_error_de_plataforma():
    """Un error del motor se traduce a ExternalPlatformError (502), sin detalles del motor."""
    with pytest.raises(ExternalPlatformError):
        await MockWarehouseClient().query("select * from silver.no_existe")


def test_calificacion_de_tablas_valida_identificadores():
    w = MockWarehouseClient()
    assert w.table("silver", "dim_persona") == "silver.dim_persona"
    with pytest.raises(ValueError):
        w.table("silver", "x; drop table y")
