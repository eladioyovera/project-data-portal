"""Mock de Unity Catalog alineado con el modelo de datos del doc 05."""

from collections import deque

from app.core.errors import NotFoundError
from app.integrations.catalog.port import (
    CatalogNode,
    ColumnInfo,
    LineageEdge,
    LineageGraph,
    SchemaNode,
    TableInfo,
    TableSummary,
)

C = ColumnInfo


def _t(
    catalog: str, schema: str, name: str, description: str, owner: str, columns: list[ColumnInfo]
) -> TableInfo:
    return TableInfo(
        full_name=f"{catalog}.{schema}.{name}",
        name=name,
        description=description,
        owner=owner,
        columns=columns,
    )


def build_tables(catalog: str) -> list[TableInfo]:
    ing, dat = "equipo-ingesta", "equipo-datos"
    tec = [
        C(name="_ingest_id", data_type="string"),
        C(name="_ingest_ts", data_type="timestamp"),
        C(name="_source_system", data_type="string"),
    ]
    return [
        _t(
            catalog,
            "bronze",
            "sgp_usuarios",
            "Usuarios y hogares extraídos del SGP",
            ing,
            [
                C(
                    name="dni",
                    data_type="string",
                    description="Documento de identidad",
                    sensitive=True,
                ),
                C(name="nombres", data_type="string", sensitive=True),
                C(name="fecha_nacimiento", data_type="date", sensitive=True),
                C(name="ubigeo", data_type="string"),
                *tec,
            ],
        ),
        _t(
            catalog,
            "bronze",
            "sgp_proyectos",
            "Proyectos y núcleos ejecutores del SGP",
            ing,
            [
                C(name="codigo_proyecto", data_type="string"),
                C(name="nombre", data_type="string"),
                C(name="monto", data_type="decimal(14,2)"),
                *tec,
            ],
        ),
        _t(
            catalog,
            "bronze",
            "excel_linea_base",
            "Instrumentos de línea base y salida (Excel)",
            ing,
            [
                C(name="codigo_emprendimiento", data_type="string"),
                C(name="variable", data_type="string"),
                C(name="valor", data_type="double"),
                C(name="momento", data_type="string", description="base | salida"),
                *tec,
            ],
        ),
        _t(
            catalog,
            "bronze",
            "drive_emprendimientos",
            "Seguimiento de emprendimientos (Drive)",
            ing,
            [
                C(name="codigo_emprendimiento", data_type="string"),
                C(name="nivel_avance", data_type="string"),
                *tec,
            ],
        ),
        _t(
            catalog,
            "silver",
            "dim_persona",
            "Usuarios y hogares depurados (seudonimizados)",
            dat,
            [
                C(name="persona_sk", data_type="bigint"),
                C(
                    name="documento_hash",
                    data_type="string",
                    description="Hash del documento",
                    sensitive=True,
                ),
                C(name="ubigeo", data_type="string"),
                C(name="fecha_registro", data_type="date"),
            ],
        ),
        _t(
            catalog,
            "silver",
            "dim_proyecto",
            "Proyectos productivos",
            dat,
            [
                C(name="proyecto_sk", data_type="bigint"),
                C(name="linea", data_type="string"),
                C(name="tipo", data_type="string"),
                C(name="monto", data_type="decimal(14,2)"),
            ],
        ),
        _t(
            catalog,
            "silver",
            "dim_emprendimiento",
            "Emprendimientos",
            dat,
            [
                C(name="emprendimiento_sk", data_type="bigint"),
                C(name="linea", data_type="string"),
                C(name="tipo", data_type="string"),
                C(name="nivel_avance", data_type="string"),
            ],
        ),
        _t(
            catalog,
            "silver",
            "fact_linea_base",
            "Variables medidas al inicio",
            dat,
            [
                C(name="emprendimiento_sk", data_type="bigint"),
                C(name="variable", data_type="string"),
                C(name="valor", data_type="double"),
            ],
        ),
        _t(
            catalog,
            "silver",
            "fact_linea_salida",
            "Variables medidas al cierre",
            dat,
            [
                C(name="emprendimiento_sk", data_type="bigint"),
                C(name="variable", data_type="string"),
                C(name="valor", data_type="double"),
            ],
        ),
        _t(
            catalog,
            "gold",
            "mart_emprendimientos_clasificacion",
            "Emprendimientos por línea, tipo, nivel de avance, región y periodo",
            dat,
            [
                C(name="linea", data_type="string"),
                C(name="tipo", data_type="string"),
                C(name="nivel_avance", data_type="string"),
                C(name="region", data_type="string"),
                C(name="periodo", data_type="string"),
                C(name="cantidad", data_type="bigint"),
            ],
        ),
        _t(
            catalog,
            "gold",
            "mart_resultados_portafolio",
            "Línea base vs. salida por variable y portafolio",
            dat,
            [
                C(name="portafolio", data_type="string"),
                C(name="variable", data_type="string"),
                C(name="valor_base", data_type="double"),
                C(name="valor_salida", data_type="double"),
            ],
        ),
    ]


def build_edges(catalog: str) -> list[LineageEdge]:
    pairs = [
        ("bronze.sgp_usuarios", "silver.dim_persona"),
        ("bronze.sgp_proyectos", "silver.dim_proyecto"),
        ("bronze.drive_emprendimientos", "silver.dim_emprendimiento"),
        ("silver.dim_proyecto", "silver.dim_emprendimiento"),
        ("bronze.excel_linea_base", "silver.fact_linea_base"),
        ("bronze.excel_linea_base", "silver.fact_linea_salida"),
        ("silver.dim_emprendimiento", "gold.mart_emprendimientos_clasificacion"),
        ("silver.dim_persona", "gold.mart_emprendimientos_clasificacion"),
        ("silver.fact_linea_base", "gold.mart_resultados_portafolio"),
        ("silver.fact_linea_salida", "gold.mart_resultados_portafolio"),
        ("silver.dim_emprendimiento", "gold.mart_resultados_portafolio"),
    ]
    return [LineageEdge(source=f"{catalog}.{s}", target=f"{catalog}.{t}") for s, t in pairs]


class MockCatalogClient:
    def __init__(self, catalog: str = "foncodes_dev") -> None:
        self._catalog = catalog
        self._tables = {t.full_name: t for t in build_tables(catalog)}
        self._edges = build_edges(catalog)

    def _table(self, full_name: str) -> TableInfo:
        try:
            return self._tables[full_name]
        except KeyError:
            raise NotFoundError(f"Tabla '{full_name}' no existe en el catálogo") from None

    async def get_tree(self) -> list[CatalogNode]:
        schemas: dict[str, list[TableSummary]] = {}
        for t in self._tables.values():
            schema = t.full_name.split(".")[1]
            schemas.setdefault(schema, []).append(TableSummary(**t.model_dump(exclude={"columns"})))
        return [
            CatalogNode(
                name=self._catalog,
                schemas=[SchemaNode(name=s, tables=ts) for s, ts in schemas.items()],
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

    async def search(self, text: str, limit: int = 20) -> list[TableSummary]:
        needle = text.strip().lower()
        if not needle:
            return []
        hits = [
            TableSummary(**t.model_dump(exclude={"columns"}))
            for t in self._tables.values()
            if needle in t.name.lower()
            or needle in t.description.lower()
            or any(needle in c.name.lower() or needle in c.description.lower() for c in t.columns)
        ]
        return hits[:limit]

    async def ping(self) -> bool:
        return True
