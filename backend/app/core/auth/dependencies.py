"""Dependencias de FastAPI para autenticar y autorizar (RF-02, RF-03, RNF-02)."""

from collections.abc import Awaitable, Callable
from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.auth.principal import Principal
from app.core.auth.roles import Role
from app.core.auth.verifiers import TokenVerifier
from app.core.errors import ForbiddenError, UnauthorizedError

_bearer = HTTPBearer(auto_error=False, description="Token de acceso de Entra ID")


async def get_current_principal(
    request: Request,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> Principal:
    """RF-03: sin token o con token inválido → 401. Sin ningún rol del portal → 403."""
    if credentials is None or credentials.scheme.lower() != "bearer" or not credentials.credentials:
        raise UnauthorizedError("Se requiere autenticación")
    verifier: TokenVerifier = request.app.state.token_verifier
    principal = await verifier.verify(credentials.credentials)
    if not principal.roles:
        raise ForbiddenError("El usuario no tiene ningún rol asignado en el portal")
    request.state.principal = principal
    return principal


CurrentPrincipal = Annotated[Principal, Depends(get_current_principal)]


def require_role(*roles: Role) -> Callable[..., Awaitable[Principal]]:
    """Exige al menos uno de los roles indicados (RF-02). Uso:

    @router.post("/x", dependencies=[Depends(require_role(Role.ADMIN, Role.DATA_ENGINEER))])
    o como parámetro: `principal: Annotated[Principal, Depends(require_role(Role.ADMIN))]`.
    """
    if not roles:
        raise ValueError("require_role necesita al menos un rol")

    async def _dependency(principal: CurrentPrincipal) -> Principal:
        if not principal.has_any(*roles):
            raise ForbiddenError("Rol insuficiente")
        return principal

    _dependency.__name__ = f"require_role_{'_'.join(r.value for r in roles)}"
    return _dependency
