"""RF-01 a RF-03, RNF-02: autenticación en la API y control de acceso por rol."""

from typing import Annotated

import httpx
import pytest
from fastapi import Depends, FastAPI
from fastapi.routing import APIRoute

from app.core.auth import Principal, Role, require_role
from app.core.auth.verifiers import MockTokenVerifier
from app.core.config import Settings
from app.core.errors import register_error_handlers
from app.core.modules import discover_modules
from app.main import MODULES_PACKAGE, create_app
from tests.conftest import auth_headers


async def test_me_sin_token_401_con_www_authenticate(client: httpx.AsyncClient):
    r = await client.get("/api/v1/me")
    assert r.status_code == 401
    assert r.headers["WWW-Authenticate"] == "Bearer"
    assert r.json()["error"]["code"] == "UNAUTHORIZED"


async def test_me_token_invalido_401(client: httpx.AsyncClient):
    r = await client.get("/api/v1/me", headers={"Authorization": "Bearer mock.intruso"})
    assert r.status_code == 401


async def test_me_esquema_distinto_de_bearer_401(client: httpx.AsyncClient):
    r = await client.get("/api/v1/me", headers={"Authorization": "Basic YWRtaW46YWRtaW4="})
    assert r.status_code == 401


async def test_usuario_sin_roles_403(client: httpx.AsyncClient):
    r = await client.get("/api/v1/me", headers=auth_headers("sin-rol"))
    assert r.status_code == 403
    assert r.json()["error"]["code"] == "FORBIDDEN"


@pytest.mark.parametrize(
    ("user", "role"),
    [
        ("admin", "admin"),
        ("ingeniero", "data_engineer"),
        ("analista", "analyst"),
        ("directivo", "viewer"),
        ("auditor", "auditor"),
    ],
)
async def test_me_por_rol(client: httpx.AsyncClient, user: str, role: str):
    r = await client.get("/api/v1/me", headers=auth_headers(user))
    assert r.status_code == 200
    assert r.json()["roles"] == [role]


async def test_mock_users_publico_en_modo_mock(client: httpx.AsyncClient):
    r = await client.get("/api/v1/auth/mock-users")
    assert r.status_code == 200
    assert {u["id"] for u in r.json()} >= {"admin", "ingeniero", "analista", "directivo", "auditor"}


async def test_mock_users_no_existe_en_modo_entra():
    settings = Settings(  # type: ignore[call-arg]
        _env_file=None,
        environment="test",
        auth_mode="entra",
        entra_tenant_id="t",
        entra_client_id="c",
        entra_audience="api://portal",
    )
    transport = httpx.ASGITransport(app=create_app(settings))
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
        assert (await c.get("/api/v1/auth/mock-users")).status_code == 404
        # y el token simulado no sirve con el verificador de Entra ID
        assert (await c.get("/api/v1/me", headers=auth_headers("admin"))).status_code == 401


async def test_todo_endpoint_no_publico_exige_autenticacion(settings: Settings):
    """Seguro por defecto (RNF-02, ADR-0015): sin token, todo lo que no es público responde 401.

    Recorre las operaciones del esquema OpenAPI, la misma vista que tiene un consumidor real.
    """
    app = create_app(settings)
    public_paths = {
        settings.api_prefix + route.path
        for d in discover_modules(MODULES_PACKAGE)
        if d.public_router is not None
        for route in d.public_router.routes
        if isinstance(route, APIRoute)
    }
    transport = httpx.ASGITransport(app=app)
    checked = 0
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
        for path, operations in app.openapi()["paths"].items():
            if path in public_paths:
                continue
            concrete = path.replace("{", "x").replace("}", "")  # parámetros con valor ficticio
            for method in operations:
                r = await c.request(method.upper(), concrete)
                assert r.status_code == 401, f"{method.upper()} {path} respondió {r.status_code}"
                checked += 1
    assert checked > 0


# --- require_role: matriz de acceso ------------------------------------------------------------
def _app_with_roles() -> FastAPI:
    app = FastAPI()
    app.state.token_verifier = MockTokenVerifier()
    register_error_handlers(app)

    @app.post("/lanzar", dependencies=[Depends(require_role(Role.ADMIN, Role.DATA_ENGINEER))])
    async def lanzar() -> dict[str, bool]:
        return {"ok": True}

    @app.get("/auditoria")
    async def auditoria(
        p: Annotated[Principal, Depends(require_role(Role.AUDITOR, Role.ADMIN))],
    ) -> dict[str, str]:
        return {"oid": p.oid}

    return app


@pytest.mark.parametrize(
    ("user", "lanzar", "auditoria"),
    [
        ("admin", 200, 200),
        ("ingeniero", 200, 403),
        ("analista", 403, 403),
        ("directivo", 403, 403),
        ("auditor", 403, 200),
        ("sin-rol", 403, 403),
    ],
)
async def test_require_role_matriz(user: str, lanzar: int, auditoria: int):
    transport = httpx.ASGITransport(app=_app_with_roles())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
        assert (await c.post("/lanzar", headers=auth_headers(user))).status_code == lanzar
        assert (await c.get("/auditoria", headers=auth_headers(user))).status_code == auditoria
        assert (await c.post("/lanzar")).status_code == 401


def test_require_role_sin_roles_es_error_de_programacion():
    with pytest.raises(ValueError, match="al menos un rol"):
        require_role()
