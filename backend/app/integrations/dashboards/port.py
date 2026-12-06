"""Puerto de visualización: Power BI Embedded y Databricks Dashboards (RF-17, ADR-0010)."""

from datetime import datetime
from enum import StrEnum
from typing import Protocol

from pydantic import BaseModel


class DashboardPlatform(StrEnum):
    POWERBI = "powerbi"
    DATABRICKS = "databricks"


class EmbedType(StrEnum):
    POWERBI = "powerbi"  # embedUrl + embedToken
    LINK = "link"  # enlace a Databricks Dashboards
    DEMO = "demo"  # vista de demostración del portal (solo en modo mock, ADR-0010)


class EmbedInfo(BaseModel):
    type: EmbedType
    embed_url: str | None = None
    embed_token: str | None = None
    expires_at: datetime | None = None


class DashboardClient(Protocol):
    async def get_embed(self, platform: DashboardPlatform, external_id: str) -> EmbedInfo:
        """Token de embebido con alcance mínimo, o enlace, para un tablero."""
        ...

    async def ping(self) -> bool: ...
