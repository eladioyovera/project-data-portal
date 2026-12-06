"""Entorno de Alembic (ADR-0016): un historial único con las tablas de todos los módulos."""

import asyncio
import importlib
import pkgutil

from alembic import context
from sqlalchemy.engine import Connection

import app.modules
from app.core.config import get_settings
from app.core.db import create_engine, metadata

# Registra en `metadata` las tablas de cada módulo que defina `tables.py`.
for info in pkgutil.iter_modules(app.modules.__path__):
    if info.ispkg and not info.name.startswith("_"):
        try:
            importlib.import_module(f"app.modules.{info.name}.tables")
        except ModuleNotFoundError as exc:
            if exc.name != f"app.modules.{info.name}.tables":
                raise

target_metadata = metadata


def _url() -> str:
    url = context.config.attributes.get("database_url") or get_settings().database_url
    return str(url)


def run_migrations_offline() -> None:
    context.configure(url=_url(), target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


def _do_run(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    engine = create_engine(_url())
    async with engine.connect() as connection:
        await connection.run_sync(_do_run)
    await engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
