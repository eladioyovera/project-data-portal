from app.core.modules import ModuleDefinition
from app.modules.tableros.router import router

definition = ModuleDefinition(
    name="tableros",
    title="Tableros",
    description="Tableros, vista de demostración e indicadores (RF-17 a RF-20)",
    router=router,
)
