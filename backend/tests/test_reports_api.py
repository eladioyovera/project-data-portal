"""Exportación de reportes a Excel (RF-21, RF-22; ADR-0022)."""

from io import BytesIO

import httpx
import pytest
from openpyxl import load_workbook

from app.modules.auditoria import InMemoryAuditRepository
from tests.conftest import auth_headers

pytestmark = pytest.mark.usefixtures("gold_app")
URL = "/api/v1/reports/export"


def sheet(content: bytes, name: str = "Datos") -> list[tuple]:
    return list(load_workbook(BytesIO(content), read_only=True)[name].iter_rows(values_only=True))


@pytest.mark.parametrize(
    ("user", "expected"),
    [("admin", 200), ("analista", 200), ("directivo", 200), ("ingeniero", 403), ("auditor", 403)],
)
async def test_rf21_exportar_por_rol(
    client: httpx.AsyncClient, audit_repo: InMemoryAuditRepository, user: str, expected: int
):
    r = await client.post(URL, json={"report": "resultados"}, headers=auth_headers(user))
    assert r.status_code == expected
    assert len(audit_repo.events) == (1 if expected == 200 else 0)


async def test_rf21_respeta_filtros_y_audita(
    client: httpx.AsyncClient, audit_repo: InMemoryAuditRepository
):
    r = await client.post(
        URL,
        json={"report": "clasificacion", "filters": {"portafolio": 2024, "departamento": "CUSCO"}},
        headers={**auth_headers("directivo"), "X-Correlation-ID": "corr-exp-1"},
    )
    assert r.status_code == 200
    assert r.headers["content-type"].startswith(
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    assert "attachment" in r.headers["content-disposition"]
    assert "dark-clasificacion-" in r.headers["content-disposition"]
    rows = sheet(r.content)
    assert rows[0][0] == "Mes (AAAAMM)"
    assert len(rows) == 1 + 3  # solo CUSCO 2024
    assert {row[2] for row in rows[1:]} == {"CUSCO"}
    about = dict(sheet(r.content, "Acerca de")[1:])
    assert about["Filtros"] == "portafolio 2024, región CUSCO"
    assert about["Exportado por"] == "Diego Directivo"
    [event] = audit_repo.events
    assert event.action == "report.export" and event.resource_id == "clasificacion"
    assert event.correlation_id == "corr-exp-1"
    assert event.details == {
        "formato": "xlsx",
        "filtros": {"portafolio": 2024, "departamento": "CUSCO"},
        "filas": 3,
    }


async def test_rf21_audita_solo_los_filtros_que_aplica(
    client: httpx.AsyncClient, audit_repo: InMemoryAuditRepository
):
    body = {"report": "resultados", "filters": {"portafolio": 2024, "departamento": "PUNO"}}
    await client.post(URL, json=body, headers=auth_headers("analista"))
    assert audit_repo.events[0].details["filtros"] == {"portafolio": 2024}


async def test_formulas_neutralizadas(client: httpx.AsyncClient):
    r = await client.post(URL, json={"report": "resultados"}, headers=auth_headers("analista"))
    names = [row[1] for row in sheet(r.content)[1:]]
    assert '\'=HYPERLINK("http://x")' in names


async def test_indicadores_una_fila_por_valor(client: httpx.AsyncClient):
    r = await client.post(URL, json={"report": "indicadores"}, headers=auth_headers("analista"))
    rows = sheet(r.content)[1:]
    assert [(row[0], row[3]) for row in rows] == [
        ("IO-01", 2024), ("IR-01", 2023), ("IR-01", 2024), ("IR-09", None),
    ]  # fmt: skip


async def test_sin_auditoria_no_hay_archivo(
    client: httpx.AsyncClient, audit_repo: InMemoryAuditRepository
):
    audit_repo.fail = True
    r = await client.post(URL, json={"report": "resultados"}, headers=auth_headers("admin"))
    assert r.status_code == 503
    assert r.json()["error"]["code"] == "AUDIT_UNAVAILABLE"


@pytest.mark.parametrize(
    "body",
    [
        {"report": "dim_persona"},
        {"report": "resultados", "format": "pdf"},
        {"report": "clasificacion", "filters": {"desde": 202400}},
    ],
)
async def test_peticion_invalida_400(client: httpx.AsyncClient, body: dict):
    assert (await client.post(URL, json=body, headers=auth_headers("admin"))).status_code == 400


async def test_tope_de_filas_422(client: httpx.AsyncClient, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr("app.modules.reportes.service.MAX_ROWS", 2)
    r = await client.post(URL, json={"report": "clasificacion"}, headers=auth_headers("admin"))
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "REPORT_TOO_LARGE"
