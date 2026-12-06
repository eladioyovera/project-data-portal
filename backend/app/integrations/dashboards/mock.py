"""Mock de visualización: siempre devuelve la vista de demostración (ADR-0010)."""

from app.integrations.dashboards.port import DashboardPlatform, EmbedInfo, EmbedType


class MockDashboardClient:
    async def get_embed(self, platform: DashboardPlatform, external_id: str) -> EmbedInfo:
        return EmbedInfo(type=EmbedType.DEMO)

    async def ping(self) -> bool:
        return True
