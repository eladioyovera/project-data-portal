"""Pruebas de la aplicación compuesta: salud, errores, correlación y OpenAPI."""

import httpx


async def test_liveness(client: httpx.AsyncClient):
    r = await client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


async def test_health_detallado_degradado_sin_base_de_datos(client: httpx.AsyncClient):
    """RNF-26 y RNF-16: sin PostgreSQL el servicio responde 'degraded', no falla."""
    r = await client.get("/api/v1/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "degraded"
    assert body["checks"]["database"] == "error"
    for name in ("pipelines", "warehouse", "catalog", "dashboards"):
        assert body["checks"][name] == "ok"
    assert body["integrations_mode"] == "mock"
    assert "salud" in body["modules"]


async def test_correlation_id_generado_y_propagado(client: httpx.AsyncClient):
    """RNF-24."""
    r = await client.get("/health")
    assert len(r.headers["X-Correlation-ID"]) == 32

    r = await client.get("/health", headers={"X-Correlation-ID": "abc-123"})
    assert r.headers["X-Correlation-ID"] == "abc-123"


async def test_correlation_id_invalido_se_reemplaza(client: httpx.AsyncClient):
    r = await client.get("/health", headers={"X-Correlation-ID": "<script>"})
    assert r.headers["X-Correlation-ID"] != "<script>"


async def test_error_con_formato_uniforme(client: httpx.AsyncClient):
    """Doc 06 §1: {"error": {"code", "message", "correlation_id"}}."""
    r = await client.get("/api/v1/no-existe", headers={"X-Correlation-ID": "corr-1"})
    assert r.status_code == 404
    assert r.json() == {
        "error": {"code": "NOT_FOUND", "message": "Not Found", "correlation_id": "corr-1"}
    }


async def test_openapi_publicado(client: httpx.AsyncClient):
    """RNF-22."""
    r = await client.get("/openapi.json")
    assert r.status_code == 200
    assert "/api/v1/health" in r.json()["paths"]
