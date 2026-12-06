"""Contrato de DashboardClient (RNF-19, RF-17, ADR-0010)."""

from app.integrations.dashboards.mock import MockDashboardClient
from app.integrations.dashboards.port import DashboardPlatform, EmbedType


async def test_mock_devuelve_vista_de_demostracion():
    embed = await MockDashboardClient().get_embed(DashboardPlatform.POWERBI, "rep-1")
    assert embed.type is EmbedType.DEMO
    assert embed.embed_token is None
