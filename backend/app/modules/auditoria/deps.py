from typing import Annotated

from fastapi import Depends

from app.core.deps import EngineDep
from app.modules.auditoria.repository import AuditRepository, SqlAuditRepository
from app.modules.auditoria.service import AuditLogger


def get_audit_repository(engine: EngineDep) -> AuditRepository:
    """Se reemplaza en pruebas con `app.dependency_overrides` (ADR-0016)."""
    return SqlAuditRepository(engine)


AuditRepositoryDep = Annotated[AuditRepository, Depends(get_audit_repository)]


def get_audit_logger(repository: AuditRepositoryDep) -> AuditLogger:
    return AuditLogger(repository)


AuditLoggerDep = Annotated[AuditLogger, Depends(get_audit_logger)]
