"""Puerto del almacén analítico: Databricks SQL (real) o DuckDB local (mock, ADR-0009).

Se usa para leer resultados de calidad (RF-09 a RF-11), indicadores y reportes (RF-18 a RF-21).
El portal solo lee: nunca escribe ni transforma datos analíticos (ADR-0001).
"""

from collections.abc import Mapping
from typing import Any, Protocol

Row = dict[str, Any]


class WarehouseClient(Protocol):
    async def query(self, statement: str, parameters: Mapping[str, Any] | None = None) -> list[Row]:
        """Ejecuta una consulta de solo lectura con parámetros nombrados (`$nombre`)."""
        ...

    def table(self, schema: str, name: str) -> str:
        """Nombre completo de una tabla para este motor (ADR-0021): `silver.x` en DuckDB,
        `<catálogo>.silver.x` en Databricks. Los módulos nunca arman el prefijo a mano."""
        ...

    async def ping(self) -> bool: ...
