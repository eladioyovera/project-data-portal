"""Repositorios de auditoría (ADR-0016). Solo insertar y consultar: nunca modificar (ADR-0017)."""

import itertools
from datetime import UTC, datetime
from typing import Protocol

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncEngine

from app.modules.auditoria.schemas import AuditEvent, AuditFilters, NewAuditEvent
from app.modules.auditoria.tables import audit_event


class AuditRepository(Protocol):
    async def add(self, event: NewAuditEvent) -> AuditEvent: ...

    async def search(
        self, filters: AuditFilters, offset: int, limit: int
    ) -> tuple[list[AuditEvent], int]:
        """Eventos más recientes primero y total de coincidencias."""
        ...


class SqlAuditRepository:
    def __init__(self, engine: AsyncEngine) -> None:
        self._engine = engine

    async def add(self, event: NewAuditEvent) -> AuditEvent:
        async with self._engine.begin() as conn:
            row = (
                await conn.execute(
                    audit_event.insert()
                    .values(**event.model_dump(mode="json"))
                    .returning(audit_event.c.id, audit_event.c.occurred_at)
                )
            ).one()
        return AuditEvent(**event.model_dump(), id=row.id, occurred_at=row.occurred_at)

    async def search(
        self, filters: AuditFilters, offset: int, limit: int
    ) -> tuple[list[AuditEvent], int]:
        conditions = []
        if filters.user_oid:
            conditions.append(audit_event.c.user_oid == filters.user_oid)
        if filters.user_email:
            conditions.append(func.lower(audit_event.c.user_email) == filters.user_email.lower())
        if filters.action:
            conditions.append(audit_event.c.action == filters.action.value)
        if filters.desde:
            conditions.append(audit_event.c.occurred_at >= filters.desde)
        if filters.hasta:
            conditions.append(audit_event.c.occurred_at < filters.hasta)
        query = select(audit_event).where(*conditions)
        async with self._engine.connect() as conn:
            total = (
                await conn.execute(select(func.count()).select_from(query.subquery()))
            ).scalar_one()
            rows = (
                await conn.execute(
                    query.order_by(audit_event.c.occurred_at.desc(), audit_event.c.id.desc())
                    .offset(offset)
                    .limit(limit)
                )
            ).all()
        return [AuditEvent.model_validate(r._mapping) for r in rows], total


class InMemoryAuditRepository:
    """Implementación para pruebas. `fail=True` simula una base no disponible."""

    def __init__(self, fail: bool = False) -> None:
        self.events: list[AuditEvent] = []
        self.fail = fail
        self._ids = itertools.count(1)

    async def add(self, event: NewAuditEvent) -> AuditEvent:
        if self.fail:
            raise ConnectionError("base de auditoría no disponible")
        stored = AuditEvent(**event.model_dump(), id=next(self._ids), occurred_at=datetime.now(UTC))
        self.events.append(stored)
        return stored

    async def search(
        self, filters: AuditFilters, offset: int, limit: int
    ) -> tuple[list[AuditEvent], int]:
        matches = [
            e
            for e in reversed(self.events)
            if (not filters.user_oid or e.user_oid == filters.user_oid)
            and (
                not filters.user_email or (e.user_email or "").lower() == filters.user_email.lower()
            )
            and (not filters.action or e.action == filters.action)
            and (not filters.desde or e.occurred_at >= filters.desde)
            and (not filters.hasta or e.occurred_at < filters.hasta)
        ]
        return matches[offset : offset + limit], len(matches)
