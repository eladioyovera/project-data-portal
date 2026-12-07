"""API de calidad (RF-09, RF-10, RF-11; ADR-0020)."""

import httpx
import pytest

from app.modules.auditoria import InMemoryAuditRepository
from tests.conftest import auth_headers

pytestmark = pytest.mark.usefixtures("quality_app")


@pytest.mark.parametrize(
    ("user", "expected"),
    [("admin", 200), ("ingeniero", 200), ("analista", 200), ("directivo", 403), ("auditor", 403)],
)
async def test_rf09_rf10_por_rol(client: httpx.AsyncClient, user: str, expected: int):
    for path in ("/api/v1/quality/runs", "/api/v1/quality/tests", "/api/v1/quality/metrics"):
        assert (await client.get(path, headers=auth_headers(user))).status_code == expected


async def test_rf09_ultima_ejecucion_por_defecto_y_fallas_primero(client: httpx.AsyncClient):
    runs = (await client.get("/api/v1/quality/runs", headers=auth_headers("analista"))).json()
    assert [r["invocation_id"] for r in runs] == ["inv-2", "inv-1"]
    assert runs[0] | {"executed_at": None} == {
        "invocation_id": "inv-2", "executed_at": None, "total": 2, "passed": 1, "warnings": 0,
        "failed": 1,
    }  # fmt: skip
    body = (await client.get("/api/v1/quality/tests", headers=auth_headers("analista"))).json()
    assert body["run"]["invocation_id"] == "inv-2"
    assert body["total"] == 2 and body["models"] == ["dim_persona", "dim_proyecto"]
    assert body["items"][0]["status"] == "fail"


async def test_rf09_filtros(client: httpx.AsyncClient):
    h = auth_headers("analista")
    r = await client.get("/api/v1/quality/tests?invocation_id=inv-1&status=warn", headers=h)
    assert [i["test"] for i in r.json()["items"]] == ["dim_persona_pct_sin_documento"]
    r = await client.get("/api/v1/quality/tests?model=dim_proyecto", headers=h)
    assert r.json()["total"] == 1
    r = await client.get("/api/v1/quality/tests?invocation_id=nada", headers=h)
    assert r.status_code == 404
    assert (await client.get("/api/v1/quality/tests?status=raro", headers=h)).status_code == 400


async def test_rf10_metricas_con_tendencia(client: httpx.AsyncClient):
    [m] = (await client.get("/api/v1/quality/metrics", headers=auth_headers("analista"))).json()
    assert m["table"] == "sgp_usuarios" and m["source"] == "sgp"
    assert m["latest"]["ingest_id"] == "ing_2"
    assert [t["ingest_id"] for t in m["trend"]] == ["ing_1", "ing_2"]


@pytest.mark.parametrize(
    ("user", "expected"),
    [("admin", 200), ("ingeniero", 200), ("analista", 403), ("directivo", 403), ("auditor", 403)],
)
async def test_rf11_duplicados_por_rol(client: httpx.AsyncClient, user: str, expected: int):
    r = await client.get("/api/v1/quality/duplicates", headers=auth_headers(user))
    assert r.status_code == expected


@pytest.mark.parametrize("user", ["admin", "ingeniero"])
async def test_rf11_enmascarado_por_defecto_sin_auditoria(
    client: httpx.AsyncClient, audit_repo: InMemoryAuditRepository, user: str
):
    body = (await client.get("/api/v1/quality/duplicates", headers=auth_headers(user))).json()
    assert body["masked"] is True and body["can_reveal"] is (user == "ingeniero")
    [c] = body["items"]
    assert c["district"] == "ABANCAY" and c["score"] == 0.95
    assert c["person_a"] == {"name": "Q••• M••• R•••", "birth": "1980", "has_document": True,
                             "sources": 2}  # fmt: skip
    assert "QUISPE" not in str(body)
    assert audit_repo.events == []


async def test_rf11_revelar_solo_data_engineer_y_se_audita(
    client: httpx.AsyncClient, audit_repo: InMemoryAuditRepository
):
    r = await client.get("/api/v1/quality/duplicates?revelar=true", headers=auth_headers("admin"))
    assert r.status_code == 403 and audit_repo.events == []
    r = await client.get(
        "/api/v1/quality/duplicates?revelar=true",
        headers={**auth_headers("ingeniero"), "X-Correlation-ID": "corr-dup-1"},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["masked"] is False
    assert body["items"][0]["person_b"]["name"] == "QUISPE MAMANI ROZA"
    assert body["items"][0]["person_b"]["birth"] == "1980-05-02"
    [event] = audit_repo.events
    assert event.action == "data.view_sensitive"
    assert event.resource_type == "quality_duplicates"
    assert event.correlation_id == "corr-dup-1"
    assert "QUISPE" not in event.model_dump_json()  # el evento no guarda los datos


async def test_rf11_sin_auditoria_no_se_revelan_503(
    client: httpx.AsyncClient, audit_repo: InMemoryAuditRepository
):
    audit_repo.fail = True
    r = await client.get(
        "/api/v1/quality/duplicates?revelar=true", headers=auth_headers("ingeniero")
    )
    assert r.status_code == 503
    assert "QUISPE" not in r.text
