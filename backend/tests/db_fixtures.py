"""Fixtures de PostgreSQL para pruebas marcadas `db` (ADR-0016).

- TEST_DATABASE_URL: base de pruebas (por defecto, la de docker compose en el puerto 5442).
- REQUIRE_DB_TESTS=1 (CI): si la base no está disponible, las pruebas fallan en lugar de omitirse.
"""

import asyncio
import os
from collections.abc import AsyncIterator
from pathlib import Path

import asyncpg
import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncEngine

from app.core.db import create_engine

TEST_DATABASE_URL = os.environ.get(
    "TEST_DATABASE_URL", "postgresql+asyncpg://portal:portal@localhost:5442/portal_test"
)
REQUIRE_DB = os.environ.get("REQUIRE_DB_TESTS") == "1"
BACKEND_DIR = Path(__file__).resolve().parents[1]


async def _ensure_database() -> None:
    url = make_url(TEST_DATABASE_URL)
    admin = await asyncpg.connect(
        user=url.username,
        password=url.password,
        host=url.host,
        port=url.port,
        database="postgres",
        timeout=3,
    )
    try:
        exists = await admin.fetchval("select 1 from pg_database where datname = $1", url.database)
        if not exists:
            await admin.execute(f'CREATE DATABASE "{url.database}"')
    finally:
        await admin.close()


@pytest.fixture(scope="session")
def migrated_database() -> str:
    try:
        asyncio.run(_ensure_database())
    except (OSError, asyncpg.PostgresError, TimeoutError) as exc:
        if REQUIRE_DB:
            pytest.fail(f"PostgreSQL de pruebas no disponible ({type(exc).__name__})")
        pytest.skip("PostgreSQL de pruebas no disponible (docker compose up db)")
    config = Config(str(BACKEND_DIR / "alembic.ini"))
    config.attributes["database_url"] = TEST_DATABASE_URL
    command.downgrade(config, "base")
    command.upgrade(config, "head")
    return TEST_DATABASE_URL


@pytest.fixture
async def db_engine(migrated_database: str) -> AsyncIterator[AsyncEngine]:
    engine = create_engine(migrated_database)
    yield engine
    async with engine.begin() as conn:
        # TRUNCATE no dispara los triggers de fila: limpia sin violar la inmutabilidad.
        await conn.execute(text("TRUNCATE audit_event, pipeline_status_cache RESTART IDENTITY"))
    await engine.dispose()
