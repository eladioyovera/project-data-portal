"""Caché de estado de pipelines (ADR-0016)."""

from typing import Protocol

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncEngine

from app.modules.pipelines.schemas import StatusSnapshot
from app.modules.pipelines.tables import pipeline_status_cache as cache


class StatusCacheRepository(Protocol):
    async def upsert(self, snapshots: list[StatusSnapshot]) -> None: ...

    async def list_all(self) -> list[StatusSnapshot]: ...

    async def get(self, pipeline_id: str) -> StatusSnapshot | None: ...


class SqlStatusCacheRepository:
    def __init__(self, engine: AsyncEngine) -> None:
        self._engine = engine

    async def upsert(self, snapshots: list[StatusSnapshot]) -> None:
        if not snapshots:
            return
        stmt = insert(cache).values([s.model_dump(mode="python") for s in snapshots])
        stmt = stmt.on_conflict_do_update(
            index_elements=[cache.c.pipeline_id],
            set_={c.name: stmt.excluded[c.name] for c in cache.columns if c.name != "pipeline_id"},
        )
        async with self._engine.begin() as conn:
            await conn.execute(stmt)

    async def list_all(self) -> list[StatusSnapshot]:
        async with self._engine.connect() as conn:
            rows = (
                await conn.execute(select(cache).order_by(cache.c.source_name, cache.c.pipeline_id))
            ).all()
        return [StatusSnapshot.model_validate(r._mapping) for r in rows]

    async def get(self, pipeline_id: str) -> StatusSnapshot | None:
        async with self._engine.connect() as conn:
            row = (
                await conn.execute(select(cache).where(cache.c.pipeline_id == pipeline_id))
            ).one_or_none()
        return StatusSnapshot.model_validate(row._mapping) if row else None


class InMemoryStatusCacheRepository:
    """Implementación para pruebas. `fail=True` simula una base no disponible."""

    def __init__(self, fail: bool = False) -> None:
        self.rows: dict[str, StatusSnapshot] = {}
        self.fail = fail

    def _check(self) -> None:
        if self.fail:
            raise ConnectionError("base no disponible")

    async def upsert(self, snapshots: list[StatusSnapshot]) -> None:
        self._check()
        self.rows.update({s.pipeline_id: s for s in snapshots})

    async def list_all(self) -> list[StatusSnapshot]:
        self._check()
        return sorted(self.rows.values(), key=lambda s: (s.source_name, s.pipeline_id))

    async def get(self, pipeline_id: str) -> StatusSnapshot | None:
        self._check()
        return self.rows.get(pipeline_id)
