"""Adaptador real: Unity Catalog REST API. Se implementa en la fase 4 (H2)."""

from app.core.config import Settings
from app.integrations._real_pending import pending, require_settings
from app.integrations.catalog.port import CatalogNode, LineageGraph, TableInfo, TableSummary


class UnityCatalogClient:
    def __init__(self, settings: Settings) -> None:
        require_settings(
            "Unity Catalog",
            databricks_host=settings.databricks_host,
            uc_catalog=settings.uc_catalog,
        )
        self._settings = settings

    async def get_tree(self) -> list[CatalogNode]:
        raise pending("Unity Catalog", "fase 4")

    async def get_table(self, full_name: str) -> TableInfo:
        raise pending("Unity Catalog", "fase 4")

    async def get_lineage(self, full_name: str) -> LineageGraph:
        raise pending("Unity Catalog", "fase 4")

    async def search(self, text: str, limit: int = 20) -> list[TableSummary]:
        raise pending("Unity Catalog", "fase 4")

    async def ping(self) -> bool:
        return False
