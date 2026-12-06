from typing import Annotated

from fastapi import Depends

from app.core.deps import EngineDep, IntegrationsDep, SettingsDep
from app.modules.pipelines.repository import SqlStatusCacheRepository, StatusCacheRepository
from app.modules.pipelines.service import PipelineService


def get_status_cache(engine: EngineDep) -> StatusCacheRepository:
    """Se reemplaza en pruebas con `app.dependency_overrides` (ADR-0016)."""
    return SqlStatusCacheRepository(engine)


def get_pipeline_service(
    integrations: IntegrationsDep,
    settings: SettingsDep,
    cache: Annotated[StatusCacheRepository, Depends(get_status_cache)],
) -> PipelineService:
    return PipelineService(integrations.pipelines, cache, settings)


PipelineServiceDep = Annotated[PipelineService, Depends(get_pipeline_service)]
