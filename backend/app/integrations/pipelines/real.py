"""Adaptador real: Azure Data Factory + Databricks Jobs. Se implementa en la fase 2 (H2)."""

from typing import Any

from app.core.config import Settings
from app.integrations._real_pending import pending, require_settings
from app.integrations.pipelines.port import PipelineInfo, RunInfo


class AdfPipelineClient:
    def __init__(self, settings: Settings) -> None:
        require_settings(
            "Azure Data Factory",
            adf_subscription_id=settings.adf_subscription_id,
            adf_resource_group=settings.adf_resource_group,
            adf_factory_name=settings.adf_factory_name,
        )
        self._settings = settings

    async def list_pipelines(self) -> list[PipelineInfo]:
        raise pending("Azure Data Factory", "fase 2")

    async def get_pipeline(self, pipeline_id: str) -> PipelineInfo:
        raise pending("Azure Data Factory", "fase 2")

    async def get_runs(self, pipeline_id: str, limit: int = 20) -> list[RunInfo]:
        raise pending("Azure Data Factory", "fase 2")

    async def get_run(self, pipeline_id: str, run_id: str) -> RunInfo:
        raise pending("Azure Data Factory", "fase 2")

    async def trigger(self, pipeline_id: str, parameters: dict[str, Any] | None = None) -> RunInfo:
        raise pending("Azure Data Factory", "fase 2")

    async def ping(self) -> bool:
        return False
