"""Calidad sin las tablas de dbt en el almacén: error controlado, no 500 crudo."""

import httpx

from tests.conftest import auth_headers


async def test_sin_tablas_de_calidad_error_controlado(client: httpx.AsyncClient):
    r = await client.get("/api/v1/quality/runs", headers=auth_headers("analista"))
    assert r.status_code in (502, 503)
    assert r.json()["error"]["code"]
