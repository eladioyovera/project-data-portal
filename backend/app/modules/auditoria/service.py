"""Registro de auditoría fail-closed (RF-22, ADR-0017)."""

from typing import Any

from app.core.auth import Principal
from app.core.errors import ServiceUnavailableError
from app.core.logging import get_correlation_id, get_logger
from app.modules.auditoria.repository import AuditRepository
from app.modules.auditoria.schemas import AuditAction, AuditEvent, NewAuditEvent

logger = get_logger(__name__)


class AuditUnavailableError(ServiceUnavailableError):
    code = "AUDIT_UNAVAILABLE"


class AuditLogger:
    """Registra eventos de auditoría. Si no puede escribir, lanza 503 y la acción no se ejecuta."""

    def __init__(self, repository: AuditRepository) -> None:
        self._repository = repository

    async def registrar(
        self,
        principal: Principal,
        action: AuditAction,
        *,
        resource_type: str | None = None,
        resource_id: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> AuditEvent:
        event = NewAuditEvent(
            user_oid=principal.oid,
            user_email=principal.email,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            details=details,
            correlation_id=get_correlation_id(),
        )
        try:
            return await self._repository.add(event)
        except Exception as exc:
            # Sin datos del usuario en el log (RNF-25): solo la acción y el tipo de error.
            logger.error(
                "auditoria_no_disponible",
                extra={"action": action.value, "error_type": type(exc).__name__},
            )
            raise AuditUnavailableError(
                "No se pudo registrar la auditoría; la acción no se ejecutó"
            ) from None
