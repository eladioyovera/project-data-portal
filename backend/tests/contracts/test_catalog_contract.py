"""Contrato de CatalogClient (RNF-19, RF-13 a RF-16)."""

from collections.abc import Callable

import pytest

from app.core.errors import NotFoundError
from app.integrations.catalog.mock import MockCatalogClient
from app.integrations.catalog.port import CatalogClient

IMPLEMENTATIONS: dict[str, Callable[[], CatalogClient]] = {
    "mock": lambda: MockCatalogClient("foncodes_dev"),
}


@pytest.fixture(params=list(IMPLEMENTATIONS))
def client(request: pytest.FixtureRequest) -> CatalogClient:
    return IMPLEMENTATIONS[request.param]()


async def test_arbol_catalogo_esquema_tabla(client: CatalogClient):
    tree = await client.get_tree()
    assert tree
    schemas = {s.name for s in tree[0].schemas}
    assert {"bronze", "silver", "gold"} <= schemas
    assert all(t.full_name.count(".") == 2 for s in tree[0].schemas for t in s.tables)


async def test_tabla_con_columnas_sensibles_etiquetadas(client: CatalogClient):
    table = await client.get_table("foncodes_dev.silver.dim_persona")
    assert table.owner and table.description
    assert table.has_sensitive_columns


async def test_linaje_de_un_indicador_llega_a_bronze(client: CatalogClient):
    """RF-14: del indicador gold hasta su fuente."""
    lineage = await client.get_lineage("foncodes_dev.gold.mart_resultados_portafolio")
    assert any(".bronze." in t for t in lineage.upstream)
    assert lineage.downstream == []
    assert lineage.edges


async def test_busqueda_por_columna(client: CatalogClient):
    hits = await client.search("nivel_avance")
    assert any(h.name == "dim_emprendimiento" for h in hits)
    assert await client.search("   ") == []


async def test_tabla_inexistente(client: CatalogClient):
    with pytest.raises(NotFoundError):
        await client.get_table("foncodes_dev.gold.no_existe")
    with pytest.raises(NotFoundError):
        await client.get_lineage("foncodes_dev.gold.no_existe")
