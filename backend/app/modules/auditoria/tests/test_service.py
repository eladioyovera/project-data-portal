"""RF-22, ADR-0017."""

import pytest

from app.core.auth import Principal, Role
from app.core.logging import _correlation_id
from app.modules.auditoria import AuditAction, AuditLogger, AuditUnavailableError
from app.modules.auditoria.repository import InMemoryAuditRepository

USER = Principal("oid-1", "Ana", "ana@example.org", frozenset({Role.ADMIN}))


async def test_registra_usuario_accion_recurso_y_correlacion():
    repo = InMemoryAuditRepository()
    token = _correlation_id.set("corr-123")
    try:
        event = await AuditLogger(repo).registrar(
            USER, AuditAction.PIPELINE_RUN, resource_type="pipeline", resource_id="pl_a"
        )
    finally:
        _correlation_id.reset(token)
    assert event.user_oid == "oid-1" and event.user_email == "ana@example.org"
    assert event.correlation_id == "corr-123"
    assert repo.events == [event]


async def test_falla_cerrado_si_no_puede_escribir():
    with pytest.raises(AuditUnavailableError) as exc:
        await AuditLogger(InMemoryAuditRepository(fail=True)).registrar(
            USER, AuditAction.AUTH_LOGIN
        )
    assert exc.value.status_code == 503
    assert exc.value.code == "AUDIT_UNAVAILABLE"
