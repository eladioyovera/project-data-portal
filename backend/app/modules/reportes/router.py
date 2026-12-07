from typing import Annotated
from urllib.parse import quote

from fastapi import APIRouter, Depends, Response

from app.core.auth import Principal, Role, require_role
from app.modules.auditoria import AuditLoggerDep
from app.modules.reportes.deps import ReportServiceDep
from app.modules.reportes.schemas import ExportRequest
from app.modules.tableros import DashboardServiceDep

router = APIRouter(prefix="/reports")

_EXPORTERS = require_role(Role.ADMIN, Role.ANALYST, Role.VIEWER)


@router.post(
    "/export",
    response_class=Response,
    responses={
        200: {"content": {"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": {}}}
    },
    summary="Exporta un reporte de gold a Excel con los filtros de la vista (RF-21, ADR-0022)",
)
async def export(
    body: ExportRequest,
    service: ReportServiceDep,
    dashboards: DashboardServiceDep,
    audit: AuditLoggerDep,
    principal: Annotated[Principal, Depends(_EXPORTERS)],
) -> Response:
    indicators = (
        await dashboards.indicators(body.filters.portafolio) if body.report == "indicadores" else []
    )
    exported = await service.export(principal, body, audit, indicators)
    return Response(
        content=exported.content,
        media_type=exported.media_type,
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{quote(exported.filename)}",
            "X-Report-Rows": str(exported.rows),
            "Cache-Control": "no-store",
        },
    )
