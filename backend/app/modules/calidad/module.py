from app.core.modules import ModuleDefinition
from app.modules.calidad.router import router

definition = ModuleDefinition(
    name="calidad",
    title="Calidad",
    description="Resultados de dbt, métricas y candidatos a duplicado (RF-09 a RF-11)",
    router=router,
)
