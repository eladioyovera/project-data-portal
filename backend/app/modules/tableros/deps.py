from typing import Annotated

from fastapi import Depends

from app.core.deps import EngineDep, IntegrationsDep, SettingsDep
from app.modules.tableros.repository import (
    DashboardRepository,
    GoldRepository,
    SqlDashboardRepository,
)
from app.modules.tableros.service import DashboardService


def get_dashboard_repository(engine: EngineDep) -> DashboardRepository:
    """Se reemplaza en pruebas con `app.dependency_overrides` (ADR-0016)."""
    return SqlDashboardRepository(engine)


def get_dashboard_service(
    integrations: IntegrationsDep,
    settings: SettingsDep,
    registry: Annotated[DashboardRepository, Depends(get_dashboard_repository)],
) -> DashboardService:
    return DashboardService(
        registry, GoldRepository(integrations.warehouse), integrations.dashboards, settings
    )


DashboardServiceDep = Annotated[DashboardService, Depends(get_dashboard_service)]
