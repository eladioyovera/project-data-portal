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
        "PERIODIC_TASKS_ENABLED": "false",
    }
)

from collections.abc import AsyncIterator, Iterator

import httpx
import pytest
from fastapi import FastAPI

from app.core.config import Settings
from app.main import create_app
from app.modules.auditoria import InMemoryAuditRepository, get_audit_repository
from app.modules.pipelines.deps import get_status_cache
from app.modules.pipelines.repository import InMemoryStatusCacheRepository

pytest_plugins = ["tests.db_fixtures", "tests.quality_fixtures"]


@pytest.fixture
def settings() -> Settings:
    return Settings(_env_file=None)  # type: ignore[call-arg]


@pytest.fixture
def audit_repo() -> InMemoryAuditRepository:
    return InMemoryAuditRepository()


@pytest.fixture
def status_cache() -> InMemoryStatusCacheRepository:
    return InMemoryStatusCacheRepository()


@pytest.fixture
def app(
    settings: Settings,
    audit_repo: InMemoryAuditRepository,
    status_cache: InMemoryStatusCacheRepository,
) -> Iterator[FastAPI]:
    """App con repositorios en memoria (ADR-0016): las pruebas de API no necesitan PostgreSQL."""
    application = create_app(settings.model_copy(update={"mock_run_duration_seconds": 0}))
    application.dependency_overrides[get_audit_repository] = lambda: audit_repo
    application.dependency_overrides[get_status_cache] = lambda: status_cache
    yield application


@pytest.fixture
async def client(app: FastAPI) -> AsyncIterator[httpx.AsyncClient]:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


def auth_headers(user: str) -> dict[str, str]:
    """Cabecera con el token simulado de un usuario de prueba (AUTH_MODE=mock)."""
    return {"Authorization": f"Bearer mock.{user}"}
