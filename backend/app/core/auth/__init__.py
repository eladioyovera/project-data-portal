"""Autenticación y autorización (RF-01 a RF-03, RNF-01, RNF-02, ADR-0007, ADR-0008, ADR-0015)."""

from app.core.auth.dependencies import CurrentPrincipal, get_current_principal, require_role
from app.core.auth.principal import Principal
from app.core.auth.roles import Role

__all__ = ["CurrentPrincipal", "Principal", "Role", "get_current_principal", "require_role"]
