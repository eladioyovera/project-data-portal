"""Dependencias comunes de FastAPI que los módulos pueden usar."""

from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncEngine

from app.core.config import Settings
from app.core.integrations import Integrations


def get_app_settings(request: Request) -> Settings:
    """Configuración de la app en curso (no la global): permite apps con distinta configuración."""
    settings: Settings = request.app.state.settings
    return settings


def get_integrations(request: Request) -> Integrations:
    integrations: Integrations = request.app.state.integrations
    return integrations


def get_engine(request: Request) -> AsyncEngine:
    engine: AsyncEngine = request.app.state.engine
    return engine


SettingsDep = Annotated[Settings, Depends(get_app_settings)]
IntegrationsDep = Annotated[Integrations, Depends(get_integrations)]
EngineDep = Annotated[AsyncEngine, Depends(get_engine)]
