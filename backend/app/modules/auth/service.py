from app.core.auth import Principal, Role
from app.core.auth.verifiers import MOCK_USERS
from app.modules.auth.schemas import MeResponse, MockUser

_ROLE_ORDER = list(Role)


def _sorted(roles: frozenset[Role]) -> list[Role]:
    return sorted(roles, key=_ROLE_ORDER.index)


def me(principal: Principal) -> MeResponse:
    return MeResponse(
        oid=principal.oid,
        name=principal.name,
        email=principal.email,
        roles=_sorted(principal.roles),
    )


def mock_users() -> list[MockUser]:
    return [MockUser(id=uid, name=p.name, roles=_sorted(p.roles)) for uid, p in MOCK_USERS.items()]
