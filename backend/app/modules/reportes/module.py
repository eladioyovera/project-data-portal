from app.core.modules import ModuleDefinition
from app.modules.reportes.router import router

definition = ModuleDefinition(
    name="reportes",
    title="Reportes",
    description="Exportación de reportes de gold a Excel (RF-21)",
    router=router,
)
