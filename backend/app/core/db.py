"""Conexión a la base propia del portal (PostgreSQL, ADR-0005).

Solo auditoría, configuración y caché de estados; nunca datos analíticos.
Las tablas y migraciones (Alembic) llegan con los módulos que las usan (fase 2).
"""

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine


def create_engine(database_url: str) -> AsyncEngine:
    return create_async_engine(database_url, pool_pre_ping=True, pool_size=5, max_overflow=5)


async def ping_database(engine: AsyncEngine) -> bool:
    try:
        async with engine.connect() as conn:
            await conn.execute(text("select 1"))
    except Exception:
        return False
    return True
