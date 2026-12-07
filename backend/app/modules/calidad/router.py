from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.core.auth import Principal, Role, require_role
from app.core.pagination import PageParamsDep
from app.modules.auditoria import AuditLoggerDep
from app.modules.calidad.deps import QualityServiceDep
from app.modules.calidad.schemas import (
    DuplicatePage,
    RunSummary,
    TableMetrics,
    TestPage,
    TestStatus,
)

router = APIRouter(prefix="/quality")

_READERS = require_role(Role.ADMIN, Role.DATA_ENGINEER, Role.ANALYST)
_STEWARDS = require_role(Role.ADMIN, Role.DATA_ENGINEER)
Identifier = Annotated[str | None, Query(pattern=r"^[A-Za-z0-9_\-.]{1,200}$")]


@router.get(
    "/runs",
    response_model=list[RunSummary],
    dependencies=[Depends(_READERS)],
    summary="Ejecuciones de dbt con totales por estado (RF-09)",
)
async def runs(service: QualityServiceDep) -> list[RunSummary]:
    return await service.runs()


@router.get(
    "/tests",
    response_model=TestPage,
    dependencies=[Depends(_READERS)],
    summary="Resultados de pruebas de dbt de una ejecución; por defecto, la última (RF-09)",
)
async def tests(
    service: QualityServiceDep,
    page: PageParamsDep,
    invocation_id: Identifier = None,
    status: TestStatus | None = None,
    model: Identifier = None,
) -> TestPage:
    return await service.tests(page, invocation_id, status, model)


@router.get(
    "/metrics",
    response_model=list[TableMetrics],
    dependencies=[Depends(_READERS)],
    summary="Métricas por tabla con tendencia por lote de ingesta (RF-10)",
)
async def metrics(service: QualityServiceDep) -> list[TableMetrics]:
    return await service.metrics()


@router.get(
    "/duplicates",
    response_model=DuplicatePage,
    summary="Candidatos a duplicado, enmascarados salvo revelar=true (RF-11, ADR-0020)",
)
async def duplicates(
    service: QualityServiceDep,
    page: PageParamsDep,
    audit: AuditLoggerDep,
    principal: Annotated[Principal, Depends(_STEWARDS)],
    reveal: Annotated[bool, Query(alias="revelar")] = False,
) -> DuplicatePage:
    return await service.duplicates(principal, page, reveal, audit)
