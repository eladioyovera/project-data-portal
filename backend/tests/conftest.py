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
from app.modules.tableros import (
    DashboardRecord,
    InMemoryDashboardRepository,
    get_dashboard_repository,
)

pytest_plugins = ["tests.db_fixtures", "tests.quality_fixtures", "tests.gold_fixtures"]

# Los dos tableros base de la migración 0002 (S-31, S-32).
DASHBOARD_ROLES = ["admin", "data_engineer", "analyst", "viewer"]
DASHBOARDS = [
    DashboardRecord(
        id="clasificacion-emprendimientos", title="Clasificación de emprendimientos",
        description="RF-18", platform="powerbi", external_id="pendiente-h2",
        allowed_roles=DASHBOARD_ROLES, demo_report="clasificacion", position=1,
    ),
    DashboardRecord(
        id="resultados-portafolio", title="Línea base y salida por portafolio",
        description="RF-19", platform="powerbi", external_id="pendiente-h2",
        allowed_roles=DASHBOARD_ROLES, demo_report="resultados", position=2,
    ),
]  # fmt: skip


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
def dashboard_repo() -> InMemoryDashboardRepository:
    return InMemoryDashboardRepository(list(DASHBOARDS))


@pytest.fixture
def app(
    settings: Settings,
    audit_repo: InMemoryAuditRepository,
    status_cache: InMemoryStatusCacheRepository,
    dashboard_repo: InMemoryDashboardRepository,
) -> Iterator[FastAPI]:
    """App con repositorios en memoria (ADR-0016): las pruebas de API no necesitan PostgreSQL."""
    application = create_app(settings.model_copy(update={"mock_run_duration_seconds": 0}))
    application.dependency_overrides[get_audit_repository] = lambda: audit_repo
    application.dependency_overrides[get_status_cache] = lambda: status_cache
    application.dependency_overrides[get_dashboard_repository] = lambda: dashboard_repo
    yield application


@pytest.fixture
async def client(app: FastAPI) -> AsyncIterator[httpx.AsyncClient]:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


def auth_headers(user: str) -> dict[str, str]:
    """Cabecera con el token simulado de un usuario de prueba (AUTH_MODE=mock)."""
    return {"Authorization": f"Bearer mock.{user}"}
