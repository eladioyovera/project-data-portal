"""Mock de Unity Catalog generado desde el proyecto dbt (ADR-0021).

Lee `mock_catalog.json`, que exporta `dbt/scripts/exportar_catalogo.py` desde los artefactos
de dbt: las mismas tablas, columnas, etiquetas `sensible` y linaje que el modelo de datos.
"""

import json
import unicodedata
from collections import deque
from functools import cache
from pathlib import Path
from typing import Any

from app.core.errors import NotFoundError
from app.integrations.catalog.port import (
    CatalogNode,
    LineageEdge,
    LineageGraph,
    SchemaNode,
    SearchHit,
    TableInfo,
    TableSummary,
)

SNAPSHOT = Path(__file__).with_name("mock_catalog.json")
PLACEHOLDER = "{catalogo}"
SCHEMA_ORDER = {"bronze": 0, "silver": 1, "gold": 2}


@cache
def _snapshot() -> dict[str, Any]:
    data: dict[str, Any] = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    return data


def _plain(text: str) -> str:
    """Minúsculas sin tildes, para buscar «poblacion» y encontrar «población»."""
    decomposed = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in decomposed if not unicodedata.combining(c))


class MockCatalogClient:
    def __init__(self, catalog: str = "foncodes_dev") -> None:
        self._catalog = catalog
        raw = json.dumps(_snapshot()).replace(PLACEHOLDER, catalog)
        data = json.loads(raw)
        self._tables = {t["full_name"]: TableInfo.model_validate(t) for t in data["tables"]}
        self._edges = [LineageEdge.model_validate(e) for e in data["edges"]]

    def _table(self, full_name: str) -> TableInfo:
        try:
            return self._tables[full_name]
        except KeyError:
            raise NotFoundError(f"La tabla '{full_name}' no existe en el catálogo") from None

    async def get_tree(self) -> list[CatalogNode]:
        schemas: dict[str, list[TableSummary]] = {}
        for t in self._tables.values():
            schema = t.full_name.split(".")[1]
            schemas.setdefault(schema, []).append(TableSummary(**t.model_dump(exclude={"columns"})))
        ordered = sorted(schemas.items(), key=lambda kv: SCHEMA_ORDER.get(kv[0], 9))
        return [
            CatalogNode(
                name=self._catalog,
                schemas=[
                    SchemaNode(name=s, tables=sorted(ts, key=lambda t: t.name)) for s, ts in ordered
                ],
            )
        ]

    async def get_table(self, full_name: str) -> TableInfo:
        return self._table(full_name)

    def _walk(self, start: str, forward: bool) -> tuple[list[str], list[LineageEdge]]:
        seen: list[str] = []
        edges: list[LineageEdge] = []
        queue = deque([start])
        while queue:
            node = queue.popleft()
            for e in self._edges:
                origin, nxt = (e.source, e.target) if forward else (e.target, e.source)
                if origin == node:
                    if e not in edges:
                        edges.append(e)
                    if nxt not in seen:
                        seen.append(nxt)
                        queue.append(nxt)
        return seen, edges

    async def get_lineage(self, full_name: str) -> LineageGraph:
        self._table(full_name)
        upstream, up_edges = self._walk(full_name, forward=False)
        downstream, down_edges = self._walk(full_name, forward=True)
        return LineageGraph(
            table=full_name, upstream=upstream, downstream=downstream, edges=up_edges + down_edges
        )

    async def search(self, text: str, limit: int = 20) -> list[SearchHit]:
        needle = _plain(text.strip())
        if not needle:
            return []
        hits: list[tuple[int, SearchHit]] = []
        for t in self._tables.values():
            columns = [
                c.name
                for c in t.columns
                if needle in _plain(c.name) or needle in _plain(c.description)
            ]
            in_name = needle in _plain(t.name)
            if in_name or columns or needle in _plain(t.description):
                hit = SearchHit(**t.model_dump(exclude={"columns"}), matched_columns=columns)
                hits.append((0 if in_name else 1, hit))
        hits.sort(key=lambda h: (h[0], h[1].full_name))
        return [h for _, h in hits[:limit]]

    async def ping(self) -> bool:
        return True
