"""Registro de tableros (PostgreSQL) y lectura de la capa gold (almacén). Solo SELECT."""

from typing import Any, Protocol

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncEngine

from app.integrations.warehouse.port import Row, WarehouseClient
from app.modules.tableros.schemas import DashboardRecord, GoldFilters
from app.modules.tableros.tables import dashboard_registry as registry


class DashboardRepository(Protocol):
    async def list_all(self) -> list[DashboardRecord]: ...


class SqlDashboardRepository:
    def __init__(self, engine: AsyncEngine) -> None:
        self._engine = engine

    async def list_all(self) -> list[DashboardRecord]:
        async with self._engine.connect() as conn:
            rows = (
                await conn.execute(select(registry).order_by(registry.c.position, registry.c.id))
            ).all()
        return [DashboardRecord.model_validate(r._mapping) for r in rows]


class InMemoryDashboardRepository:
    def __init__(self, records: list[DashboardRecord] | None = None) -> None:
        self.records = records if records is not None else []

    async def list_all(self) -> list[DashboardRecord]:
        return sorted(self.records, key=lambda r: (r.position, r.id))


def _where(filters: GoldFilters, months: bool = True) -> tuple[str, dict[str, Any]]:
    clauses: list[str] = ["1 = 1"]
    params: dict[str, Any] = {}
    if filters.portafolio is not None:
        clauses.append("portafolio = $portafolio")
        params["portafolio"] = filters.portafolio
    if filters.departamento:
        clauses.append("departamento = $departamento")
        params["departamento"] = filters.departamento
    if months and filters.desde is not None:
        clauses.append("anio_mes >= $desde")
        params["desde"] = filters.desde
    if months and filters.hasta is not None:
        clauses.append("anio_mes <= $hasta")
        params["hasta"] = filters.hasta
    return " and ".join(clauses), params


class GoldRepository:
    """Consultas de la capa gold que comparten la vista de demostración y la exportación
    (ADR-0022): lo que se ve es lo que se exporta."""

    def __init__(self, warehouse: WarehouseClient) -> None:
        self._w = warehouse

    def _t(self, name: str) -> str:
        return self._w.table("gold", name)

    async def classification_options(self) -> Row:
        """SQL portable (DuckDB y Databricks): tres consultas simples en vez de agregados de
        listas propios de cada motor."""
        table = self._t("mart_emprendimientos_clasificacion")
        portfolios = await self._w.query(
            f"select distinct portafolio from {table} order by portafolio"
        )
        regions = await self._w.query(
            f"""select distinct departamento from {table}
            where departamento is not null order by departamento"""
        )
        span = await self._w.query(
            f"select min(anio_mes) as mes_min, max(anio_mes) as mes_max from {table}"
        )
        return {
            "portafolios": [int(r["portafolio"]) for r in portfolios],
            "departamentos": [r["departamento"] for r in regions],
            **span[0],
        }

    async def classification_by_month(self, filters: GoldFilters) -> list[Row]:
        where, params = _where(filters)
        return await self._w.query(
            f"""
            select anio_mes, linea, tipo, nivel_avance as nivel,
                sum(emprendimientos) as value
            from {self._t("mart_emprendimientos_clasificacion")}
            where {where}
            group by anio_mes, linea, tipo, nivel_avance
            order by anio_mes, linea, tipo, nivel_avance
            """,
            params,
        )

    async def classification_detail(self, filters: GoldFilters, limit: int) -> list[Row]:
        where, params = _where(filters)
        return await self._w.query(
            f"""
            select anio_mes, portafolio, departamento, linea, tipo, nivel_avance, emprendimientos
            from {self._t("mart_emprendimientos_clasificacion")}
            where {where}
            order by anio_mes, portafolio, departamento, linea, tipo, nivel_avance
            limit $limit
            """,
            {**params, "limit": limit},
        )

    async def results(self, filters: GoldFilters) -> list[Row]:
        where, params = _where(GoldFilters(portafolio=filters.portafolio), months=False)
        return await self._w.query(
            f"""
            select portafolio, variable_codigo, variable_nombre, unidad, emprendimientos,
                promedio_base, promedio_salida, cambio_absoluto, cambio_porcentual
            from {self._t("mart_resultados_portafolio")}
            where {where}
            order by portafolio, variable_codigo
            """,
            params,
        )

    async def results_portfolios(self) -> list[int]:
        rows = await self._w.query(
            f"""select distinct portafolio from {self._t("mart_resultados_portafolio")}
            order by portafolio"""
        )
        return [int(r["portafolio"]) for r in rows]

    async def indicator_definitions(self) -> list[Row]:
        return await self._w.query(
            f"""
            select codigo, nombre, tipo, formula, fuente, periodicidad, responsable, unidad
            from {self._t("ref_indicador_definicion")}
            order by codigo
            """
        )

    async def indicator_values(self, portafolio: int | None) -> list[Row]:
        where = "1 = 1" if portafolio is None else "portafolio = $portafolio"
        params = {} if portafolio is None else {"portafolio": portafolio}
        return await self._w.query(
            f"""
            select indicador_codigo as codigo, portafolio, valor, numerador, denominador,
                cast(null as integer) as emprendimientos, fecha_corte
            from {self._t("ind_operativos")} where {where}
            union all
            select indicador_codigo, portafolio, valor, null, null, emprendimientos, fecha_corte
            from {self._t("ind_resultado")} where {where}
            order by codigo, portafolio
            """,
            params,
        )
