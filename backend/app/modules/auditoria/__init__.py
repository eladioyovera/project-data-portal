"""Módulo `auditoria`: registro y consulta de eventos (RF-22, RF-23, ADR-0017).

API pública para otros módulos:
- `AuditLoggerDep`: dependencia de FastAPI que entrega un `AuditLogger`.
- `AuditAction`: acciones auditables.
- `get_audit_repository`: punto de reemplazo del repositorio en pruebas.
"""

from app.modules.auditoria.deps import AuditLoggerDep, get_audit_repository
from app.modules.auditoria.repository import InMemoryAuditRepository
from app.modules.auditoria.schemas import AuditAction
from app.modules.auditoria.service import AuditLogger, AuditUnavailableError

__all__ = [
    "AuditAction",
    "AuditLogger",
    "AuditLoggerDep",
    "AuditUnavailableError",
    "InMemoryAuditRepository",
    "get_audit_repository",
]
