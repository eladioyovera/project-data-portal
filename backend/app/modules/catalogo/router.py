from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query

from app.core.auth import Principal, Role, require_role
from app.modules.catalogo.deps import CatalogServiceDep
from app.modules.catalogo.schemas import CatalogTree, Lineage, SearchResult, TableDetail

router = APIRouter(prefix="/catalog")

# Todos excepto viewer (doc 06 §3.4).
_READERS = require_role(Role.ADMIN, Role.DATA_ENGINEER, Role.ANALYST, Role.AUDITOR)
FullName = Annotated[
    str,
    Path(
        pattern=r"^[A-Za-z0-9_]{1,64}\.[A-Za-z0-9_]{1,64}\.[A-Za-z0-9_]{1,128}$",
        description="catalogo.esquema.tabla",
    ),
]


@router.get(
    "/tree",
    response_model=list[CatalogTree],
    dependencies=[Depends(_READERS)],
    summary="Catálogos, esquemas y tablas (RF-13)",
)
async def tree(service: CatalogServiceDep) -> list[CatalogTree]:
    return await service.tree()


@router.get(
    "/tables/{full_name}",
    response_model=TableDetail,
    summary="Metadatos, columnas y etiquetas sensibles (RF-13, RF-16)",
)
async def table(
    full_name: FullName,
    service: CatalogServiceDep,
    principal: Annotated[Principal, Depends(_READERS)],
) -> TableDetail:
    return await service.table(principal, full_name)


@router.get(
    "/tables/{full_name}/lineage",
    response_model=Lineage,
    dependencies=[Depends(_READERS)],
    summary="Linaje aguas arriba y abajo (RF-14)",
)
async def lineage(full_name: FullName, service: CatalogServiceDep) -> Lineage:
    return await service.lineage(full_name)


@router.get(
    "/search",
    response_model=list[SearchResult],
    dependencies=[Depends(_READERS)],
    summary="Búsqueda de tablas y columnas por nombre o descripción (RF-15)",
)
async def search(
    service: CatalogServiceDep,
    q: Annotated[str, Query(min_length=2, max_length=100)],
) -> list[SearchResult]:
    return await service.search(q)
