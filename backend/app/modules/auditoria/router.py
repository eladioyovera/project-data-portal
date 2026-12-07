from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.core.auth import Role, require_role
from app.core.pagination import Page, PageParamsDep
from app.modules.auditoria.deps import AuditRepositoryDep
from app.modules.auditoria.schemas import AuditAction, AuditEvent, AuditFilters

router = APIRouter()


@router.get(
    "/audit/events",
    response_model=Page[AuditEvent],
    dependencies=[Depends(require_role(Role.AUDITOR, Role.ADMIN))],
    summary="Consultar el registro de auditoría (RF-23)",
)
async def list_events(
    repository: AuditRepositoryDep,
    page: PageParamsDep,
    user_oid: Annotated[str | None, Query(max_length=64)] = None,
    user_email: Annotated[str | None, Query(max_length=254)] = None,
    action: AuditAction | None = None,
    desde: datetime | None = None,
    hasta: datetime | None = None,
) -> Page[AuditEvent]:
    filters = AuditFilters(
        user_oid=user_oid, user_email=user_email, action=action, desde=desde, hasta=hasta
    )
    items, total = await repository.search(filters, page.offset, page.page_size)
    return Page[AuditEvent](items=items, total=total, page=page.page, page_size=page.page_size)
