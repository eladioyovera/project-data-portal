from fastapi import APIRouter, Request

from app.core.db import ping_database
from app.core.deps import EngineDep, IntegrationsDep, SettingsDep
from app.modules.salud import service
from app.modules.salud.schemas import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse, summary="Estado del servicio (RNF-26)")
async def health(
    request: Request,
    settings: SettingsDep,
    integrations: IntegrationsDep,
    engine: EngineDep,
) -> HealthResponse:
    checks = {"database": lambda: ping_database(engine)}
    for name, client in integrations.pingables().items():
        checks[name] = client.ping
    results = await service.run_checks(checks)
    return HealthResponse(
        status=service.overall(results),
        version=request.app.version,
        environment=settings.environment.value,
        integrations_mode=settings.integrations_mode.value,
        auth_mode=settings.auth_mode.value,
        modules=[m.name for m in request.app.state.modules],
        checks=results,
    )
