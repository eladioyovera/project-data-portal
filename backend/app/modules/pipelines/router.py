from typing import Annotated

from fastapi import APIRouter, Body, Depends, Path, status

from app.core.auth import Principal, Role, require_role
from app.core.pagination import Page, PageParamsDep
from app.modules.auditoria import AuditLoggerDep
from app.modules.pipelines.deps import PipelineServiceDep
from app.modules.pipelines.schemas import (
    PipelineDetail,
    PipelineStatusItem,
    RunItem,
    TriggerRequest,
)

router = APIRouter(prefix="/pipelines")

_READERS = require_role(Role.ADMIN, Role.DATA_ENGINEER, Role.ANALYST)
_OPERATORS = require_role(Role.ADMIN, Role.DATA_ENGINEER)
PipelineId = Annotated[str, Path(pattern=r"^[A-Za-z0-9_\-]{1,100}$")]
RunId = Annotated[str, Path(pattern=r"^[A-Za-z0-9_\-.]{1,200}$")]


@router.get(
    "",
    response_model=Page[PipelineStatusItem],
    dependencies=[Depends(_READERS)],
    summary="Semáforo por fuente (RF-04)",
)
async def list_pipelines(
    service: PipelineServiceDep, page: PageParamsDep
) -> Page[PipelineStatusItem]:
    items = await service.list_status()
    selected = items[page.offset : page.offset + page.page_size]
    return Page[PipelineStatusItem](
        items=selected, total=len(items), page=page.page, page_size=page.page_size
    )


@router.get(
    "/{pipeline_id}",
    response_model=PipelineDetail,
    dependencies=[Depends(_OPERATORS)],
    summary="Detalle y último estado (RF-04)",
)
async def get_pipeline(pipeline_id: PipelineId, service: PipelineServiceDep) -> PipelineDetail:
    return await service.detail(pipeline_id)


@router.get(
    "/{pipeline_id}/runs",
    response_model=Page[RunItem],
    dependencies=[Depends(_OPERATORS)],
    summary="Historial de ejecuciones (RF-05)",
)
async def list_runs(
    pipeline_id: PipelineId, service: PipelineServiceDep, page: PageParamsDep
) -> Page[RunItem]:
    return await service.runs(pipeline_id, page)


@router.get(
    "/{pipeline_id}/runs/{run_id}",
    response_model=RunItem,
    dependencies=[Depends(_OPERATORS)],
    summary="Estado y errores de una ejecución (RF-07)",
)
async def get_run(pipeline_id: PipelineId, run_id: RunId, service: PipelineServiceDep) -> RunItem:
    return await service.run(pipeline_id, run_id)


@router.post(
    "/{pipeline_id}/run",
    response_model=RunItem,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Lanzar una ejecución (RF-06); registra auditoría antes de lanzar (ADR-0017)",
)
async def trigger_run(
    pipeline_id: PipelineId,
    service: PipelineServiceDep,
    audit: AuditLoggerDep,
    principal: Annotated[Principal, Depends(_OPERATORS)],
    body: Annotated[TriggerRequest | None, Body()] = None,
) -> RunItem:
    parameters = dict(body.parameters) if body else {}
    return await service.trigger(principal, pipeline_id, parameters, audit)
