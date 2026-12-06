from fastapi import APIRouter, Response, status

from app.core.auth import CurrentPrincipal
from app.core.config import AuthMode
from app.core.deps import SettingsDep
from app.core.errors import NotFoundError
from app.modules.auditoria import AuditAction, AuditLoggerDep
from app.modules.auth import service
from app.modules.auth.schemas import MeResponse, MockUser

router = APIRouter()
public_router = APIRouter()


@router.get("/me", response_model=MeResponse, summary="Usuario actual y sus roles (RF-01, RF-02)")
async def me(principal: CurrentPrincipal) -> MeResponse:
    return service.me(principal)


@router.post(
    "/auth/session",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Registrar el inicio de sesión en auditoría (RF-22, ADR-0017)",
)
async def register_session(principal: CurrentPrincipal, audit: AuditLoggerDep) -> Response:
    """El frontend lo llama tras el login. Si la auditoría falla (503), no se concede el acceso."""
    await audit.registrar(principal, AuditAction.AUTH_LOGIN, resource_type="portal")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@public_router.get(
    "/auth/mock-users",
    response_model=list[MockUser],
    summary="Usuarios de prueba (solo AUTH_MODE=mock, ADR-0015)",
)
async def mock_users(settings: SettingsDep) -> list[MockUser]:
    if settings.auth_mode is not AuthMode.MOCK:
        raise NotFoundError("Not Found")
    return service.mock_users()
