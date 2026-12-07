"""API de tableros e indicadores (RF-17 a RF-20; ADR-0010, S-31 a S-33)."""

import httpx
import pytest
from fastapi import FastAPI

from app.core.config import IntegrationsMode
from app.core.deps import get_app_settings
from tests.conftest import auth_headers

pytestmark = pytest.mark.usefixtures("gold_app")
CLASIF = "/api/v1/dashboards/clasificacion-emprendimientos"
RESULT = "/api/v1/dashboards/resultados-portafolio"


@pytest.mark.parametrize(
    ("user", "count"),
    [("admin", 2), ("ingeniero", 2), ("analista", 2), ("directivo", 2), ("auditor", 0)],
)
async def test_rf17_tableros_segun_rol(client: httpx.AsyncClient, user: str, count: int):
    r = await client.get("/api/v1/dashboards", headers=auth_headers(user))
    assert r.status_code == 200
    assert len(r.json()) == count


async def test_rf17_embebido_mock_es_demo_y_tablero_ajeno_404(client: httpx.AsyncClient):
    r = await client.get(f"{CLASIF}/embed", headers=auth_headers("directivo"))
    assert r.json()["type"] == "demo"
    # El auditor no tiene el tablero: 404, no revela que existe.
    assert (await client.get(f"{CLASIF}/embed", headers=auth_headers("auditor"))).status_code == 404
    r = await client.get("/api/v1/dashboards/no-existe/embed", headers=auth_headers("admin"))
    assert r.status_code == 404


async def test_rf18_clasificacion_al_ultimo_mes_y_evolucion(client: httpx.AsyncClient):
    r = await client.get(f"{CLASIF}/demo-data?portafolio=2024", headers=auth_headers("directivo"))
    body = r.json()
    assert body["kind"] == "clasificacion" and body["corte"] == 202412
    assert body["total"] == 7  # solo el último mes, no la suma de meses
    assert body["por_nivel"] == [
        {"label": "Inicial", "value": 2},
        {"label": "En desarrollo", "value": 4},
        {"label": "Consolidado", "value": 1},
    ]
    assert [e["anio_mes"] for e in body["evolucion"]][:1] == [202411]
    assert body["options"]["portafolios"] == [2023, 2024]


async def test_rf18_filtros_region_y_periodo(client: httpx.AsyncClient):
    h = auth_headers("analista")
    r = await client.get(f"{CLASIF}/demo-data?departamento=CUSCO&hasta=202411", headers=h)
    body = r.json()
    assert body["corte"] == 202411 and body["total"] == 3
    r = await client.get(f"{CLASIF}/demo-data?portafolio=2025", headers=h)
    assert r.json()["total"] == 0 and r.json()["corte"] is None


@pytest.mark.parametrize(
    "query", ["desde=202413", "portafolio=1900", "departamento=cusco;drop", "hasta=abc"]
)
async def test_rf18_filtros_invalidos_400(client: httpx.AsyncClient, query: str):
    r = await client.get(f"{CLASIF}/demo-data?{query}", headers=auth_headers("analista"))
    assert r.status_code == 400


async def test_rf19_resultados_por_portafolio(client: httpx.AsyncClient):
    r = await client.get(f"{RESULT}/demo-data?portafolio=2024", headers=auth_headers("directivo"))
    body = r.json()
    assert body["kind"] == "resultados"
    assert [v["variable_codigo"] for v in body["variables"]] == ["ventas_mensuales"]
    assert body["options"]["portafolios"] == [2023, 2024]
    assert {i["codigo"] for i in body["indicadores"]} == {"IR-01", "IR-09"}


async def test_demo_data_404_en_modo_real(app: FastAPI, client: httpx.AsyncClient):
    real = app.state.settings.model_copy(update={"integrations_mode": IntegrationsMode.REAL})
    app.dependency_overrides[get_app_settings] = lambda: real
    r = await client.get(f"{CLASIF}/demo-data", headers=auth_headers("admin"))
    assert r.status_code == 404


async def test_rf20_indicadores_con_definicion_y_valores(client: httpx.AsyncClient):
    r = await client.get("/api/v1/indicators", headers=auth_headers("auditor"))
    assert r.status_code == 200
    by_code = {i["codigo"]: i for i in r.json()}
    io = by_code["IO-01"]
    assert io["formula"] and io["fuente"] and io["periodicidad"]
    assert io["valores"][0]["numerador"] == 917.0
    assert [v["portafolio"] for v in by_code["IR-01"]["valores"]] == [2023, 2024]
    assert by_code["IR-09"]["valores"] == []
    r = await client.get("/api/v1/indicators?portafolio=2023", headers=auth_headers("auditor"))
    assert [v["portafolio"] for v in {i["codigo"]: i for i in r.json()}["IR-01"]["valores"]] == [
        2023
    ]
