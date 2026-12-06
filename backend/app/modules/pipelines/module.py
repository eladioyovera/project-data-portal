from app.core.modules import ModuleDefinition, PeriodicTask
from app.modules.pipelines.router import router
from app.modules.pipelines.tasks import refresh_interval, refresh_status_cache

definition = ModuleDefinition(
    name="pipelines",
    title="Pipelines",
    description="Estado, historial y ejecución bajo demanda (RF-04 a RF-07)",
    router=router,
    periodic_tasks=[
        PeriodicTask(
            name="pipelines.refresh_status_cache",
            interval_seconds=refresh_interval,
            run=refresh_status_cache,
        )
    ],
)
