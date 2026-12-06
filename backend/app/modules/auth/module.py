from app.core.modules import ModuleDefinition
from app.modules.auth.router import public_router, router

definition = ModuleDefinition(
    name="auth",
    title="Autenticación",
    description="Usuario actual y usuarios de prueba",
    router=router,
    public_router=public_router,
)
