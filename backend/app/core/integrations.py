"""Contenedor de integraciones tipado por puertos (ADR-0003).

Los módulos solo conocen este contenedor y los puertos; los adaptadores concretos
se instancian en `app.core.composition`, que ningún módulo importa.
"""

from dataclasses import dataclass
from typing import Protocol

from app.integrations.catalog.port import CatalogClient
from app.integrations.dashboards.port import DashboardClient
from app.integrations.pipelines.port import PipelineClient
from app.integrations.warehouse.port import WarehouseClient


class Pingable(Protocol):
    async def ping(self) -> bool: ...


@dataclass(frozen=True)
class Integrations:
    pipelines: PipelineClient
    warehouse: WarehouseClient
    catalog: CatalogClient
    dashboards: DashboardClient

    def pingables(self) -> dict[str, Pingable]:
        return {
            "pipelines": self.pipelines,
            "warehouse": self.warehouse,
            "catalog": self.catalog,
            "dashboards": self.dashboards,
        }
