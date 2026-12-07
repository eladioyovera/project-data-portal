"""Calidad de datos (RF-09 a RF-11): resultados de dbt, métricas y candidatos a duplicado."""

from typing import Any

from app.core.auth import Principal
from app.core.errors import ForbiddenError, NotFoundError
from app.core.pagination import PageParams
from app.core.privacy import can_view_sensitive, mask_date, mask_name
from app.modules.auditoria import AuditAction, AuditLogger
from app.modules.calidad.repository import QualityRepository
from app.modules.calidad.schemas import (
    DuplicateCandidate,
    DuplicatePage,
    Metric,
    PersonView,
    RunSummary,
    TableMetrics,
    TestPage,
    TestResult,
    TestStatus,
)

TREND_BATCHES = 6


class QualityService:
    def __init__(self, repository: QualityRepository) -> None:
        self._repo = repository

    async def runs(self, limit: int = 20) -> list[RunSummary]:
        return [RunSummary.model_validate(r) for r in await self._repo.runs(limit)]

    async def tests(
        self,
        page: PageParams,
        invocation_id: str | None,
        status: TestStatus | None,
        model: str | None,
    ) -> TestPage:
        runs = await self._repo.runs(limit=200)
        if invocation_id is None:
            run = runs[0] if runs else None
        else:
            run = next((r for r in runs if r["invocation_id"] == invocation_id), None)
            if run is None:
                raise NotFoundError(f"La ejecución '{invocation_id}' no existe")
        if run is None:
            return TestPage(items=[], total=0, page=page.page, page_size=page.page_size,
                            run=None, models=[])  # fmt: skip
        rows, total, models = await self._repo.tests(
            run["invocation_id"], status.value if status else None, model, page.offset,
            page.page_size,
        )  # fmt: skip
        return TestPage(
            items=[TestResult.model_validate(r) for r in rows],
            total=total,
            page=page.page,
            page_size=page.page_size,
            run=RunSummary.model_validate(run),
            models=models,
        )

    async def metrics(self) -> list[TableMetrics]:
        by_table: dict[str, list[dict[str, Any]]] = {}
        for row in await self._repo.metrics(TREND_BATCHES):
            by_table.setdefault(row["table"], []).append(row)
        return [
            TableMetrics(
                table=table,
                source=rows[-1]["source"],
                latest=Metric.model_validate(rows[-1]),
                trend=[Metric.model_validate(r) for r in rows],
            )
            for table, rows in by_table.items()
        ]

    async def duplicates(
        self, principal: Principal, page: PageParams, reveal: bool, audit: AuditLogger
    ) -> DuplicatePage:
        """RF-11, ADR-0020: enmascarado por defecto; revelar exige data_engineer y se audita
        antes de devolver los datos (fail-closed)."""
        allowed = can_view_sensitive(principal)
        if reveal and not allowed:
            raise ForbiddenError("Su rol no puede ver datos personales sin enmascarar")
        rows, total = await self._repo.duplicates(page.offset, page.page_size)
        if reveal:
            await audit.registrar(
                principal,
                AuditAction.DATA_VIEW_SENSITIVE,
                resource_type="quality_duplicates",
                details={"pagina": page.page, "registros": len(rows)},
            )

        def person(r: dict[str, Any], p: str) -> PersonView:
            birth = r[f"{p}_birth"]
            return PersonView(
                name=r[f"{p}_name"] if reveal else mask_name(r[f"{p}_name"]),
                birth=(birth.isoformat() if birth else None) if reveal else mask_date(birth),
                has_document=bool(r[f"{p}_has_document"]),
                sources=int(r[f"{p}_sources"]),
            )

        return DuplicatePage(
            items=[
                DuplicateCandidate(
                    id=r["id"],
                    score=float(r["score"]),
                    ubigeo=r["ubigeo"],
                    district=r["district"],
                    status=r["status"],
                    detected_at=r["detected_at"],
                    person_a=person(r, "a"),
                    person_b=person(r, "b"),
                )
                for r in rows
            ],
            total=total,
            page=page.page,
            page_size=page.page_size,
            masked=not reveal,
            can_reveal=allowed,
        )
