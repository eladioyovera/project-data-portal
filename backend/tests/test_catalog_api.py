"""API de catálogo (RF-13 a RF-16; ADR-0020, ADR-0021)."""

import httpx
import pytest

from app.modules.auditoria import InMemoryAuditRepository
from tests.conftest import auth_headers

PERSONA = "foncodes_dev.silver.dim_persona"
MART = "foncodes_dev.gold.mart_resultados_portafolio"


@pytest.mark.parametrize(
    ("user", "expected"),
    [("admin", 200), ("ingeniero", 200), ("analista", 200), ("auditor", 200), ("directivo", 403)],
)
async def test_todos_salvo_viewer(client: httpx.AsyncClient, user: str, expected: int):
    for path in (
        "/api/v1/catalog/tree",
        f"/api/v1/catalog/tables/{PERSONA}",
        f"/api/v1/catalog/tables/{MART}/lineage",
        "/api/v1/catalog/search?q=persona",
    ):
        assert (await client.get(path, headers=auth_headers(user))).status_code == expected


async def test_rf13_arbol_por_capas_con_descripcion(client: httpx.AsyncClient):
    [cat] = (await client.get("/api/v1/catalog/tree", headers=auth_headers("analista"))).json()
    assert cat["name"] == "foncodes_dev"
    assert [s["name"] for s in cat["schemas"]] == ["bronze", "silver", "gold"]
    tables = [t for s in cat["schemas"] for t in s["tables"]]
    assert all(t["description"] for t in tables)


@pytest.mark.parametrize(("user", "restricted"), [("analista", True), ("ingeniero", False)])
async def test_rf16_columnas_sensibles_etiquetadas_y_restringidas(
    client: httpx.AsyncClient, audit_repo: InMemoryAuditRepository, user: str, restricted: bool
):
    r = await client.get(f"/api/v1/catalog/tables/{PERSONA}", headers=auth_headers(user))
    body = r.json()
    assert body["owner"] == "equipo-datos" and body["schema_name"] == "silver"
    assert body["has_sensitive_columns"] is True
    cols = {c["name"]: c for c in body["columns"]}
    assert cols["nombre_completo"]["sensitive"] is True
    assert cols["nombre_completo"]["restricted"] is restricted
    assert cols["ubigeo"] == cols["ubigeo"] | {"sensitive": False, "restricted": False}
    assert audit_repo.events == []  # ver metadatos no es ver datos (S-06)


async def test_rf14_linaje_de_indicador_hasta_bronze_por_niveles(client: httpx.AsyncClient):
    r = await client.get(f"/api/v1/catalog/tables/{MART}/lineage", headers=auth_headers("analista"))
    body = r.json()
    levels = {n["full_name"]: n["level"] for n in body["nodes"]}
    assert levels[MART] == 0
    assert any(n["schema_name"] == "bronze" for n in body["nodes"])
    assert all(lv <= 0 for lv in levels.values())  # un mart no tiene nada aguas abajo
    # cada arista avanza de izquierda a derecha
    assert all(levels[e["source"]] < levels[e["target"]] for e in body["edges"])


async def test_rf15_busqueda_por_columna_sin_tildes(client: httpx.AsyncClient):
    h = auth_headers("analista")
    hits = (await client.get("/api/v1/catalog/search?q=nivel_avance", headers=h)).json()
    dim = next(x for x in hits if x["name"] == "dim_emprendimiento")
    assert "nivel_avance" in dim["matched_columns"]
    hits = (await client.get("/api/v1/catalog/search?q=resolucion", headers=h)).json()
    assert any(x["name"] == "dim_persona" for x in hits)  # «resolución» en la descripción
    assert (await client.get("/api/v1/catalog/search?q=a", headers=h)).status_code == 400


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("/api/v1/catalog/tables/foncodes_dev.gold.no_existe", 404),
        ("/api/v1/catalog/tables/foncodes_dev.gold.no_existe/lineage", 404),
        ("/api/v1/catalog/tables/sin_puntos", 400),
    ],
)
async def test_tabla_invalida_o_inexistente(client: httpx.AsyncClient, path: str, expected: int):
    assert (await client.get(path, headers=auth_headers("admin"))).status_code == expected
