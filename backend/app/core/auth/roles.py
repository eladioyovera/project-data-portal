"""Roles del portal y su correspondencia con los App Roles de Entra ID (ADR-0007)."""

from enum import StrEnum


class Role(StrEnum):
    ADMIN = "admin"
    DATA_ENGINEER = "data_engineer"
    ANALYST = "analyst"
    VIEWER = "viewer"
    AUDITOR = "auditor"


APP_ROLE_PREFIX = "portal."


def roles_from_claim(values: object) -> frozenset[Role]:
    """Traduce el claim `roles` (p. ej. ["portal.admin"]) a roles del portal; ignora el resto."""
    if not isinstance(values, list):
        return frozenset()
    known = {f"{APP_ROLE_PREFIX}{r.value}": r for r in Role}
    return frozenset(known[v] for v in values if isinstance(v, str) and v in known)
