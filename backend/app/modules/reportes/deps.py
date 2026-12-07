from typing import Annotated

from fastapi import Depends

from app.core.deps import IntegrationsDep
from app.modules.reportes.service import ReportService
from app.modules.tableros import GoldRepository


def get_report_service(integrations: IntegrationsDep) -> ReportService:
    return ReportService(GoldRepository(integrations.warehouse))


ReportServiceDep = Annotated[ReportService, Depends(get_report_service)]
