"""Punto de composición (ADR-0003, ADR-0011).

Único lugar donde se eligen e instancian los adaptadores concretos según
`INTEGRATIONS_MODE`. Los módulos reciben las integraciones por dependencia
(`app.core.deps`) y solo conocen los puertos.
"""

from app.core.config import IntegrationsMode, Settings
from app.core.integrations import Integrations


def build_integrations(settings: Settings) -> Integrations:
    if settings.integrations_mode is IntegrationsMode.MOCK:
        from app.integrations.catalog.mock import MockCatalogClient
        from app.integrations.dashboards.mock import MockDashboardClient
        from app.integrations.pipelines.mock import MockPipelineClient
        from app.integrations.warehouse.mock import MockWarehouseClient

        return Integrations(
            pipelines=MockPipelineClient(run_duration_seconds=settings.mock_run_duration_seconds),
            warehouse=MockWarehouseClient(settings.local_duckdb_path),
            catalog=MockCatalogClient(settings.uc_catalog),
            dashboards=MockDashboardClient(),
        )

    from app.integrations.catalog.real import UnityCatalogClient
    from app.integrations.dashboards.real import PowerBIDashboardClient
    from app.integrations.pipelines.real import AdfPipelineClient
    from app.integrations.warehouse.real import DatabricksWarehouseClient

    return Integrations(
        pipelines=AdfPipelineClient(settings),
        warehouse=DatabricksWarehouseClient(settings),
        catalog=UnityCatalogClient(settings),
        dashboards=PowerBIDashboardClient(settings),
    )
