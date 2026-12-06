"""Adaptador real: Power BI REST (GenerateToken) y Databricks Dashboards. Fase 5 (H2)."""

from app.core.config import Settings
from app.integrations._real_pending import pending, require_settings
from app.integrations.dashboards.port import DashboardPlatform, EmbedInfo


class PowerBIDashboardClient:
    def __init__(self, settings: Settings) -> None:
        require_settings("Power BI", powerbi_workspace_id=settings.powerbi_workspace_id)
        self._settings = settings

    async def get_embed(self, platform: DashboardPlatform, external_id: str) -> EmbedInfo:
        raise pending("Power BI", "fase 5")

    async def ping(self) -> bool:
        return False
