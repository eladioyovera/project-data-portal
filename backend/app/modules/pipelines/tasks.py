"""Tarea periódica que actualiza la caché del semáforo (RNF-13)."""

from fastapi import FastAPI

from app.core.config import Settings
from app.core.integrations import Integrations
from app.modules.pipelines.repository import SqlStatusCacheRepository
from app.modules.pipelines.service import PipelineService


async def refresh_status_cache(app: FastAPI) -> None:
    settings: Settings = app.state.settings
    integrations: Integrations = app.state.integrations
    service = PipelineService(
        integrations.pipelines, SqlStatusCacheRepository(app.state.engine), settings
    )
    await service.refresh_cache()


def refresh_interval(app: FastAPI) -> float:
    settings: Settings = app.state.settings
    return settings.pipeline_status_refresh_seconds
