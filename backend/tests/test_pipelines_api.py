"""API de pipelines (RF-04 a RF-07): roles, ejecución con auditoría y validaciones."""

import httpx
import pytest

from app.modules.auditoria import InMemoryAuditRepository
from tests.conftest import auth_headers

READERS = {"admin": 200, "ingeniero": 200, "analista": 200, "directivo": 403, "auditor": 403}
OPERATORS = {"admin": 200, "ingeniero": 200, "analista": 403, "directivo": 403, "auditor": 403}


@pytest.mark.parametrize(("user", "expected"), READERS.items())
async def test_semaforo_por_rol(client: httpx.AsyncClient, user: str, expected: int):
    r = await client.get("/api/v1/pipelines", headers=auth_headers(user))
    assert r.status_code == expected
    if expected == 200:
        body = r.json()
        assert body["total"] == 5 and body["page"] == 1
        item = next(i for i in body["items"] if i["id"] == "pl_drive_emprendimientos")
        assert item["status"] == "error" and item["last_error"]
        assert {"captured_at", "stale", "rows_loaded", "last_success"} <= item.keys()


@pytest.mark.parametrize(
    "path",
    [
        "/api/v1/pipelines/pl_sgp_usuarios",
        "/api/v1/pipelines/pl_sgp_usuarios/runs",
        "/api/v1/pipelines/pl_sgp_usuarios/runs/hist-pl_sgp_usuarios-1",
    ],
)
@pytest.mark.parametrize(("user", "expected"), OPERATORS.items())
async def test_detalle_historial_y_ejecucion_solo_operadores(
    client: httpx.AsyncClient, path: str, user: str, expected: int
):
    assert (await client.get(path, headers=auth_headers(user))).status_code == expected


@pytest.mark.parametrize(
    ("user", "expected"), {**OPERATORS, "admin": 202, "ingeniero": 202}.items()
)
async def test_lanzar_por_rol(
    client: httpx.AsyncClient, audit_repo: InMemoryAuditRepository, user: str, expected: int
):
    r = await client.post("/api/v1/pipelines/pl_sgp_usuarios/run", headers=auth_headers(user))
    assert r.status_code == expected
    assert len(audit_repo.events) == (1 if expected == 202 else 0)


async def test_lanzar_registra_auditoria_y_se_ve_el_estado_final(
    client: httpx.AsyncClient, audit_repo: InMemoryAuditRepository
):
    r = await client.post(
        "/api/v1/pipelines/pl_sgp_usuarios/run",
        json={"parameters": {"fecha_corte": "2026-12-06", "completo": True}},
        headers={**auth_headers("ingeniero"), "X-Correlation-ID": "corr-run-1"},
    )
    assert r.status_code == 202
    run = r.json()
    [event] = audit_repo.events
    assert event.action == "pipeline.run" and event.user_oid == "mock-ingeniero"
    assert event.correlation_id == "corr-run-1"
    assert event.details == {"parameters": {"fecha_corte": "2026-12-06", "completo": True}}

    # Con duración simulada 0, la ejecución ya terminó (criterio de terminado de la fase 2).
    r = await client.get(
        f"/api/v1/pipelines/pl_sgp_usuarios/runs/{run['run_id']}", headers=auth_headers("ingeniero")
    )
    assert r.status_code == 200 and r.json()["status"] == "succeeded"


async def test_ejecucion_fallida_muestra_actividad_y_mensaje(client: httpx.AsyncClient):
    """RF-07."""
    r = await client.post(
        "/api/v1/pipelines/pl_drive_emprendimientos/run", headers=auth_headers("admin")
    )
    run_id = r.json()["run_id"]
    r = await client.get(
        f"/api/v1/pipelines/pl_drive_emprendimientos/runs/{run_id}", headers=auth_headers("admin")
    )
    body = r.json()
    assert body["status"] == "failed"
    assert body["error"]["activity"] and body["error"]["message"]


async def test_sin_auditoria_no_se_lanza_503(
    client: httpx.AsyncClient, audit_repo: InMemoryAuditRepository
):
    audit_repo.fail = True
    r = await client.post("/api/v1/pipelines/pl_sgp_usuarios/run", headers=auth_headers("admin"))
    assert r.status_code == 503
    assert r.json()["error"]["code"] == "AUDIT_UNAVAILABLE"
    runs = await client.get(
        "/api/v1/pipelines/pl_sgp_usuarios/runs?page_size=1", headers=auth_headers("admin")
    )
    assert runs.json()["items"][0]["run_id"].startswith("hist-")  # no hubo ejecución nueva


@pytest.mark.parametrize(
    "body",
    [
        {"parameters": {"1invalida": "x"}},
        {"parameters": {"a": {"anidado": 1}}},
        {"parameters": {f"p{i}": i for i in range(21)}},
    ],
    ids=["clave", "valor-anidado", "demasiados"],
)
async def test_parametros_invalidos_400(client: httpx.AsyncClient, body: dict):
    r = await client.post(
        "/api/v1/pipelines/pl_sgp_usuarios/run", json=body, headers=auth_headers("admin")
    )
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "VALIDATION_ERROR"


async def test_pipeline_inexistente_404(client: httpx.AsyncClient):
    for method, path in [
        ("GET", "/api/v1/pipelines/no-existe"),
        ("POST", "/api/v1/pipelines/no-existe/run"),
        ("GET", "/api/v1/pipelines/pl_sgp_usuarios/runs/no-existe"),
    ]:
        r = await client.request(method, path, headers=auth_headers("admin"))
        assert r.status_code == 404, path


async def test_historial_paginado(client: httpx.AsyncClient):
    r = await client.get(
        "/api/v1/pipelines/pl_sgp_usuarios/runs?page=2&page_size=3", headers=auth_headers("admin")
    )
    body = r.json()
    assert (body["total"], body["page"], body["page_size"], len(body["items"])) == (10, 2, 3, 3)
    assert body["items"][0]["duration_seconds"] > 0
