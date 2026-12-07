from app.core.modules import ModuleDefinition
from app.modules.catalogo.router import router

definition = ModuleDefinition(
    name="catalogo",
    title="Catálogo",
    description="Catálogo, linaje y búsqueda desde Unity Catalog (RF-13 a RF-16)",
    router=router,
)
