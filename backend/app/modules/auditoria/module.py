from app.core.modules import ModuleDefinition
from app.modules.auditoria.router import router

definition = ModuleDefinition(
    name="auditoria",
    title="Auditoría",
    description="Registro inmutable de acciones sensibles (RF-22, RF-23)",
    router=router,
)
