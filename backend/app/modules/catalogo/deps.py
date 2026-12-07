from typing import Annotated

from fastapi import Depends

from app.core.deps import IntegrationsDep
from app.modules.catalogo.service import CatalogService


def get_catalog_service(integrations: IntegrationsDep) -> CatalogService:
    return CatalogService(integrations.catalog)


CatalogServiceDep = Annotated[CatalogService, Depends(get_catalog_service)]
