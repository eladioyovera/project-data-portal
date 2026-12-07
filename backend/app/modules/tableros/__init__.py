"""Módulo `tableros`: tableros, vista de demostración e indicadores (RF-17 a RF-20).

API pública para otros módulos:
- `GoldRepository` y `GoldFilters`: consultas de gold que comparten la vista y la exportación
  (ADR-0022).
- `DashboardServiceDep`: para exportar los indicadores con la misma lógica que la vista.
- `get_dashboard_repository`, `InMemoryDashboardRepository`, `DashboardRecord`: reemplazo del
  registro en pruebas.
"""

from app.modules.tableros.deps import DashboardServiceDep, get_dashboard_repository
from app.modules.tableros.repository import GoldRepository, InMemoryDashboardRepository
from app.modules.tableros.schemas import DashboardRecord, GoldFilters, Indicator

__all__ = [
    "DashboardRecord",
    "DashboardServiceDep",
    "GoldFilters",
    "GoldRepository",
    "InMemoryDashboardRepository",
    "Indicator",
    "get_dashboard_repository",
]
