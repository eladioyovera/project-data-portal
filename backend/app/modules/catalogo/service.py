"""Catálogo, linaje y búsqueda (RF-13 a RF-16). Solo metadatos: nunca valores (ADR-0020)."""

from app.core.auth import Principal
from app.core.privacy import can_view_sensitive
from app.integrations.catalog.port import CatalogClient, LineageGraph
from app.modules.catalogo.schemas import (
    CatalogTree,
    ColumnDetail,
    Lineage,
    LineageLink,
    LineageNode,
    SchemaTree,
    SearchResult,
    TableDetail,
    TableNode,
)


def _parts(full_name: str) -> tuple[str, str, str]:
    catalog, schema, name = full_name.split(".", 2)
    return catalog, schema, name


def _levels(graph: LineageGraph) -> dict[str, int]:
    """Nivel de cada tabla para dibujar el grafo de izquierda a derecha: el camino más largo
    desde (o hacia) la tabla consultada, así cada arista avanza al menos una columna."""
    levels = {graph.table: 0}
    up, down = set(graph.upstream), set(graph.downstream)
    for _ in range(len(up) + len(down) + 1):
        changed = False
        for e in graph.edges:
            if e.target in levels and e.source in up:
                candidate = levels[e.target] - 1
                if candidate < levels.get(e.source, 0):
                    levels[e.source], changed = candidate, True
            if e.source in levels and e.target in down:
                candidate = levels[e.source] + 1
                if candidate > levels.get(e.target, 0):
                    levels[e.target], changed = candidate, True
        if not changed:
            break
    return levels


class CatalogService:
    def __init__(self, client: CatalogClient) -> None:
        self._client = client

    async def tree(self) -> list[CatalogTree]:
        return [
            CatalogTree(
                name=c.name,
                schemas=[
                    SchemaTree(
                        name=s.name,
                        tables=[
                            TableNode(full_name=t.full_name, name=t.name, description=t.description)
                            for t in s.tables
                        ],
                    )
                    for s in c.schemas
                ],
            )
            for c in await self._client.get_tree()
        ]

    async def table(self, principal: Principal, full_name: str) -> TableDetail:
        info = await self._client.get_table(full_name)
        allowed = can_view_sensitive(principal)
        catalog, schema, name = _parts(info.full_name)
        return TableDetail(
            full_name=info.full_name,
            name=name,
            catalog=catalog,
            schema_name=schema,
            description=info.description,
            owner=info.owner,
            has_sensitive_columns=info.has_sensitive_columns,
            columns=[
                ColumnDetail(
                    name=c.name,
                    data_type=c.data_type,
                    description=c.description,
                    sensitive=c.sensitive,
                    restricted=c.sensitive and not allowed,
                )
                for c in info.columns
            ],
        )

    async def lineage(self, full_name: str) -> Lineage:
        graph = await self._client.get_lineage(full_name)
        levels = _levels(graph)
        names = [graph.table, *graph.upstream, *graph.downstream]
        return Lineage(
            table=graph.table,
            nodes=[
                LineageNode(
                    full_name=n,
                    name=_parts(n)[2],
                    schema_name=_parts(n)[1],
                    level=levels.get(n, 0),
                )
                for n in sorted(set(names), key=lambda n: (levels.get(n, 0), n))
            ],
            edges=[LineageLink(source=e.source, target=e.target) for e in graph.edges],
        )

    async def search(self, text: str) -> list[SearchResult]:
        return [
            SearchResult(
                full_name=h.full_name,
                name=h.name,
                schema_name=_parts(h.full_name)[1],
                description=h.description,
                matched_columns=h.matched_columns,
            )
            for h in await self._client.search(text, limit=20)
        ]
