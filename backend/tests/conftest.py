import os

# Entorno de pruebas aislado: sin .env del desarrollador ni base de datos real.
os.environ.update(
    {
        "ENVIRONMENT": "test",
        "INTEGRATIONS_MODE": "mock",
        "AUTH_MODE": "mock",
        "DATABASE_URL": "postgresql+asyncpg://portal:portal@127.0.0.1:1/portal",
        "LOCAL_DUCKDB_PATH": "",
        "LOG_LEVEL": "WARNING",
    }
)

from collections.abc import AsyncIterator

import httpx
import pytest

from app.core.config import Settings
from app.main import create_app


@pytest.fixture
def settings() -> Settings:
    return Settings(_env_file=None)  # type: ignore[call-arg]


@pytest.fixture
async def client(settings: Settings) -> AsyncIterator[httpx.AsyncClient]:
    app = create_app(settings)
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


def auth_headers(user: str) -> dict[str, str]:
    """Cabecera con el token simulado de un usuario de prueba (AUTH_MODE=mock)."""
    return {"Authorization": f"Bearer mock.{user}"}
