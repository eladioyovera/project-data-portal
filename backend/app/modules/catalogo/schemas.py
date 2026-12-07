from pydantic import BaseModel


class TableNode(BaseModel):
    full_name: str
    name: str
    description: str


class SchemaTree(BaseModel):
    name: str
    tables: list[TableNode]


class CatalogTree(BaseModel):
    name: str
    schemas: list[SchemaTree]


class ColumnDetail(BaseModel):
    name: str
    data_type: str
    description: str
    sensitive: bool
    restricted: bool  # sensible y el usuario no puede ver sus valores (ADR-0020)


class TableDetail(BaseModel):
    full_name: str
    name: str
    catalog: str
    schema_name: str
    description: str
    owner: str
    has_sensitive_columns: bool
    columns: list[ColumnDetail]


class LineageNode(BaseModel):
    full_name: str
    name: str
    schema_name: str
    level: int  # < 0 aguas arriba, 0 la tabla consultada, > 0 aguas abajo


class LineageLink(BaseModel):
    source: str
    target: str


class Lineage(BaseModel):
    table: str
    nodes: list[LineageNode]
    edges: list[LineageLink]


class SearchResult(BaseModel):
    full_name: str
    name: str
    schema_name: str
    description: str
    matched_columns: list[str]
