"""Mock del almacén sobre DuckDB.

Con `LOCAL_DUCKDB_PATH` apunta al archivo generado por `dbt build --target local`
(fase 3); sin él usa una base en memoria vacía. Se abre en solo lectura.
"""

import asyncio
import re
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import duckdb

from app.core.errors import AppError, ExternalPlatformError
from app.integrations.warehouse.port import Row

_READ_ONLY = re.compile(r"^\s*(select|with)\b", re.IGNORECASE)


class MockWarehouseClient:
    def __init__(self, duckdb_path: str = "") -> None:
        self._path = duckdb_path

    def _connect(self) -> duckdb.DuckDBPyConnection:
        if self._path:
            if not Path(self._path).exists():
                raise ExternalPlatformError(
                    f"No existe la base DuckDB '{self._path}'. Ejecute `dbt build --target local`."
                )
            return duckdb.connect(self._path, read_only=True)
        return duckdb.connect(":memory:")

    def _run(self, statement: str, parameters: Mapping[str, Any] | None) -> list[Row]:
        if not _READ_ONLY.match(statement):
            raise AppError("El almacén solo admite consultas de lectura", code="READ_ONLY")
        with self._connect() as con:
            cursor = con.execute(statement, dict(parameters or {}))
            columns = [d[0] for d in cursor.description or []]
            return [dict(zip(columns, row, strict=True)) for row in cursor.fetchall()]

    async def query(self, statement: str, parameters: Mapping[str, Any] | None = None) -> list[Row]:
        return await asyncio.to_thread(self._run, statement, parameters)

    async def ping(self) -> bool:
        try:
            await self.query("select 1 as ok")
        except AppError:
            return False
        return True
