from typing import Annotated

from fastapi import Depends

from app.core.deps import IntegrationsDep
from app.modules.calidad.repository import QualityRepository
from app.modules.calidad.service import QualityService


def get_quality_service(integrations: IntegrationsDep) -> QualityService:
    return QualityService(QualityRepository(integrations.warehouse))


QualityServiceDep = Annotated[QualityService, Depends(get_quality_service)]
