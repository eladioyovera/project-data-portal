from dataclasses import dataclass

from app.core.auth.roles import Role


@dataclass(frozen=True)
class Principal:
    """Usuario autenticado. `oid` es el id de objeto de Entra ID (doc 05, audit_event.user_oid)."""

    oid: str
    name: str
    email: str | None
    roles: frozenset[Role]

    def has_any(self, *roles: Role) -> bool:
        return bool(self.roles.intersection(roles))
