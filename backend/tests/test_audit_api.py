"""RF-22, RF-23: registro de inicio de sesión y consulta de auditoría."""

import httpx
import pytest

from app.modules.auditoria import InMemoryAuditRepository
from tests.conftest import auth_headers


async def test_inicio_de_sesion_se_audita(
    client: httpx.AsyncClient, audit_repo: InMemoryAuditRepository
):
    r = await client.post("/api/v1/auth/session", headers=auth_headers("analista"))
    assert r.status_code == 204
    [event] = audit_repo.events
    assert (event.action, event.user_oid) == ("auth.login", "mock-analista")


async def test_inicio_de_sesion_sin_auditoria_503(
    client: httpx.AsyncClient, audit_repo: InMemoryAuditRepository
):
    audit_repo.fail = True
    r = await client.post("/api/v1/auth/session", headers=auth_headers("analista"))
    assert r.status_code == 503


@pytest.mark.parametrize(
    ("user", "expected"),
    [("admin", 200), ("auditor", 200), ("ingeniero", 403), ("analista", 403), ("directivo", 403)],
)
async def test_consulta_de_auditoria_por_rol(client: httpx.AsyncClient, user: str, expected: int):
    r = await client.get("/api/v1/audit/events", headers=auth_headers(user))
    assert r.status_code == expected


async def test_filtros_y_paginacion(client: httpx.AsyncClient):
    for user in ("analista", "ingeniero", "analista"):
        await client.post("/api/v1/auth/session", headers=auth_headers(user))
    await client.post("/api/v1/pipelines/pl_sgp_usuarios/run", headers=auth_headers("ingeniero"))

    r = await client.get("/api/v1/audit/events?page_size=2", headers=auth_headers("auditor"))
    body = r.json()
    assert body["total"] == 4 and len(body["items"]) == 2
    assert body["items"][0]["action"] == "pipeline.run"  # más reciente primero

    r = await client.get(
        "/api/v1/audit/events?user_oid=mock-analista", headers=auth_headers("auditor")
    )
    assert r.json()["total"] == 2
    r = await client.get("/api/v1/audit/events?action=pipeline.run", headers=auth_headers("admin"))
    assert r.json()["total"] == 1
    r = await client.get("/api/v1/audit/events?action=no-existe", headers=auth_headers("admin"))
    assert r.status_code == 400


async def test_la_api_no_permite_modificar_eventos(client: httpx.AsyncClient):
    """RF-22: inmutable desde la interfaz."""
    for method in ("PUT", "PATCH", "DELETE"):
        r = await client.request(method, "/api/v1/audit/events", headers=auth_headers("admin"))
        assert r.status_code == 405
