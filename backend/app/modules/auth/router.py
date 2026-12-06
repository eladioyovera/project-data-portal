from fastapi import APIRouter

from app.core.auth import CurrentPrincipal
from app.core.config import AuthMode
from app.core.deps import SettingsDep
from app.core.errors import NotFoundError
from app.modules.auth import service
from app.modules.auth.schemas import MeResponse, MockUser

router = APIRouter()
public_router = APIRouter()


@router.get("/me", response_model=MeResponse, summary="Usuario actual y sus roles (RF-01, RF-02)")
async def me(principal: CurrentPrincipal) -> MeResponse:
    return service.me(principal)


@public_router.get(
    "/auth/mock-users",
    response_model=list[MockUser],
    summary="Usuarios de prueba (solo AUTH_MODE=mock, ADR-0015)",
)
async def mock_users(settings: SettingsDep) -> list[MockUser]:
    if settings.auth_mode is not AuthMode.MOCK:
        raise NotFoundError("Not Found")
    return service.mock_users()
