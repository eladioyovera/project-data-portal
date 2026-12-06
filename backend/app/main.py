"""Composición de la aplicación: núcleo + integraciones + módulos de dominio."""

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from enum import Enum

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.auth import get_current_principal
from app.core.composition import build_integrations, build_token_verifier
from app.core.config import Settings, get_settings
from app.core.db import create_engine
from app.core.errors import register_error_handlers
from app.core.logging import CorrelationIdMiddleware, configure_logging, get_logger
from app.core.modules import PeriodicTask, discover_modules, select_modules

VERSION = "0.1.0"
MODULES_PACKAGE = "app.modules"


async def _run_periodically(app: FastAPI, task: PeriodicTask) -> None:
    logger = get_logger("app.tasks")
    while True:
        try:
            await task.run(app)
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("tarea_periodica_fallida", extra={"task": task.name})
        await asyncio.sleep(task.interval_seconds(app))


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    configure_logging(settings.log_level)
    logger = get_logger("app")
    modules = select_modules(discover_modules(MODULES_PACKAGE), settings.enabled_module_names)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        logger.info(
            "inicio",
            extra={
                "environment": settings.environment.value,
                "integrations_mode": settings.integrations_mode.value,
                "auth_mode": settings.auth_mode.value,
                "modules": [m.name for m in modules],
            },
        )
        tasks = []
        if settings.periodic_tasks_enabled:
            tasks = [
                asyncio.create_task(_run_periodically(app, t), name=t.name)
                for m in modules
                for t in m.periodic_tasks
            ]
        yield
        for t in tasks:
            t.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        await app.state.engine.dispose()

    app = FastAPI(
        title="Portal Maestro de Datos — API",
        version=VERSION,
        description="Capa de control sobre ADF, Databricks, Unity Catalog y Power BI (FONCODES).",
        docs_url="/docs",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )
    app.state.settings = settings
    app.state.integrations = build_integrations(settings)
    app.state.token_verifier = build_token_verifier(settings)
    app.state.engine = create_engine(settings.database_url)
    app.state.modules = modules

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Authorization", "Content-Type", "X-Correlation-ID"],
        expose_headers=["X-Correlation-ID"],
    )
    app.add_middleware(CorrelationIdMiddleware)
    register_error_handlers(app)

    @app.get("/health", include_in_schema=False)
    async def liveness() -> dict[str, str]:
        """Liveness para Docker/orquestadores. El detalle está en `{api_prefix}/health`."""
        return {"status": "ok"}

    for module in modules:
        tags: list[str | Enum] = [*module.tags] or [module.title]
        if module.public_router is not None:
            app.include_router(module.public_router, prefix=settings.api_prefix, tags=tags)
        if module.router is not None:
            app.include_router(
                module.router,
                prefix=settings.api_prefix,
                tags=tags,
                dependencies=[Depends(get_current_principal)],
            )

    return app


app = create_app()
