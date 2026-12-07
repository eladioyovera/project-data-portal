"""Adaptador real: Databricks SQL Statement Execution API. Se implementa en la fase 4 (H2)."""

from collections.abc import Mapping
from typing import Any

from app.core.config import Settings
from app.integrations._real_pending import pending, require_settings
from app.integrations.warehouse.port import Row


class DatabricksWarehouseClient:
    def __init__(self, settings: Settings) -> None:
        require_settings(
            "Databricks SQL",
            databricks_host=settings.databricks_host,
            databricks_warehouse_id=settings.databricks_warehouse_id,
        )
        self._settings = settings

    def table(self, schema: str, name: str) -> str:
        return f"{self._settings.uc_catalog}.{schema}.{name}"

    async def query(self, statement: str, parameters: Mapping[str, Any] | None = None) -> list[Row]:
        raise pending("Databricks SQL", "fase 4")

    async def ping(self) -> bool:
        return False
