from typing import Annotated

from fastapi import APIRouter, Path, Query

from app.core.auth import CurrentPrincipal
from app.modules.tableros.deps import DashboardServiceDep
from app.modules.tableros.schemas import (
    ClassificationDemo,
    Dashboard,
    Embed,
    GoldFilters,
    Indicator,
    ResultsDemo,
)

router = APIRouter()

DashboardId = Annotated[str, Path(pattern=r"^[a-z0-9-]{1,64}$")]


@router.get(
    "/dashboards",
    response_model=list[Dashboard],
    summary="Tableros permitidos para el rol (RF-17)",
)
async def dashboards(principal: CurrentPrincipal, service: DashboardServiceDep) -> list[Dashboard]:
    return await service.list_dashboards(principal)


@router.get(
    "/dashboards/{dashboard_id}/embed",
    response_model=Embed,
    summary="Embebido de Power BI, enlace a Databricks o vista de demostración (RF-17)",
)
async def embed(
    dashboard_id: DashboardId, principal: CurrentPrincipal, service: DashboardServiceDep
) -> Embed:
    return await service.embed(principal, dashboard_id)


@router.get(
    "/dashboards/{dashboard_id}/demo-data",
    response_model=ClassificationDemo | ResultsDemo,
    summary="Datos agregados de gold para la vista de demostración; solo en modo mock "
    "(RF-18, RF-19, ADR-0010)",
)
async def demo_data(
    dashboard_id: DashboardId,
    principal: CurrentPrincipal,
    service: DashboardServiceDep,
    filters: Annotated[GoldFilters, Query()],
) -> ClassificationDemo | ResultsDemo:
    return await service.demo_data(principal, dashboard_id, filters)


@router.get(
    "/indicators",
    response_model=list[Indicator],
    summary="Indicadores con fórmula, fuente, periodicidad y valores (RF-20)",
)
async def indicators(
    _: CurrentPrincipal,
    service: DashboardServiceDep,
    portafolio: Annotated[int | None, Query(ge=2000, le=2100)] = None,
) -> list[Indicator]:
    return await service.indicators(portafolio)
