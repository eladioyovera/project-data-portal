from app.core.modules import ModuleDefinition
from app.modules.salud.router import router

definition = ModuleDefinition(
    name="salud",
    title="Salud",
    description="Estado del servicio y de sus dependencias",
    public_router=router,
)
