"""Puerto de gobierno: Unity Catalog (RF-13 a RF-16, ADR-0004)."""

from typing import Protocol

from pydantic import BaseModel


class ColumnInfo(BaseModel):
    name: str
    data_type: str
    description: str = ""
    sensitive: bool = False  # etiqueta `sensible = true` en Unity Catalog (RF-16)


class TableSummary(BaseModel):
    full_name: str  # catalogo.esquema.tabla
    name: str
    description: str = ""
    owner: str = ""


class TableInfo(TableSummary):
    columns: list[ColumnInfo] = []

    @property
    def has_sensitive_columns(self) -> bool:
        return any(c.sensitive for c in self.columns)


class SearchHit(TableSummary):
    matched_columns: list[str] = []  # columnas cuyo nombre o descripción coincide


class SchemaNode(BaseModel):
    name: str
    tables: list[TableSummary]


class CatalogNode(BaseModel):
    name: str
    schemas: list[SchemaNode]


class LineageEdge(BaseModel):
    source: str  # full_name de la tabla origen
    target: str  # full_name de la tabla destino


class LineageGraph(BaseModel):
    table: str
    upstream: list[str]
    downstream: list[str]
    edges: list[LineageEdge]


class CatalogClient(Protocol):
    async def get_tree(self) -> list[CatalogNode]: ...

    async def get_table(self, full_name: str) -> TableInfo:
        """Lanza NotFoundError si no existe."""
        ...

    async def get_lineage(self, full_name: str) -> LineageGraph:
        """Linaje completo aguas arriba y abajo. Lanza NotFoundError si no existe."""
        ...

    async def search(self, text: str, limit: int = 20) -> list[SearchHit]:
        """Busca por nombre o descripción de tabla o columna (sin distinguir tildes ni
        mayúsculas)."""
        ...

    async def ping(self) -> bool: ...
