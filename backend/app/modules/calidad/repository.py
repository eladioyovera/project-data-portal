"""Lectura de resultados de calidad del almacén (ADR-0019). Solo SELECT parametrizados."""

from typing import Any

from app.integrations.warehouse.port import Row, WarehouseClient


class QualityRepository:
    def __init__(self, warehouse: WarehouseClient) -> None:
        self._w = warehouse

    def _t(self, name: str) -> str:
        return self._w.table("silver", name)

    async def runs(self, limit: int) -> list[Row]:
        return await self._w.query(
            f"""
            select invocation_id, max(ejecutado_en) as executed_at, count(*) as total,
                sum(case when estado = 'pass' then 1 else 0 end) as passed,
                sum(case when estado = 'warn' then 1 else 0 end) as warnings,
                sum(case when estado in ('fail', 'error') then 1 else 0 end) as failed
            from {self._t("quality_test_results")}
            group by invocation_id
            order by executed_at desc, invocation_id
            limit $limit
            """,
            {"limit": limit},
        )

    async def tests(
        self, invocation_id: str, status: str | None, model: str | None, offset: int, limit: int
    ) -> tuple[list[Row], int, list[str]]:
        where = "invocation_id = $invocation"
        params: dict[str, Any] = {"invocation": invocation_id}
        if status:
            where += " and estado = $status"
            params["status"] = status
        if model:
            where += " and modelo = $model"
            params["model"] = model
        table = self._t("quality_test_results")
        rows = await self._w.query(
            f"""
            select prueba as test, modelo as model, columna as column, estado as status,
                severidad as severity, fallas as failures, mensaje as message,
                duracion_segundos as duration_seconds
            from {table}
            where {where}
            order by case estado when 'fail' then 0 when 'error' then 0 when 'warn' then 1
                else 2 end, modelo, prueba
            limit $limit offset $offset
            """,
            {**params, "limit": limit, "offset": offset},
        )
        total = await self._w.query(f"select count(*) as n from {table} where {where}", params)
        models = await self._w.query(
            f"""
            select distinct modelo as model from {table}
            where invocation_id = $invocation and modelo is not null order by modelo
            """,
            {"invocation": invocation_id},
        )
        return rows, int(total[0]["n"]), [m["model"] for m in models]

    async def metrics(self, batches: int) -> list[Row]:
        return await self._w.query(
            f"""
            select * from (
                select tabla as table, fuente as source, ingest_id, ingest_ts, filas as rows,
                    duplicados as duplicates, filas_con_nulos as rows_with_nulls,
                    fuera_de_rango as out_of_range, pct_duplicados as pct_duplicates,
                    pct_nulos as pct_nulls, pct_fuera_de_rango as pct_out_of_range,
                    pct_completitud as pct_completeness,
                    row_number() over (partition by tabla order by ingest_ts desc) as reciente
                from {self._t("quality_metrics")}
            ) as m
            where reciente <= $batches
            order by "table", ingest_ts
            """,
            {"batches": batches},
        )

    async def duplicates(self, offset: int, limit: int) -> tuple[list[Row], int]:
        persona, ubigeo = self._t("dim_persona"), self._t("dim_ubigeo")
        table = self._t("quality_duplicate_candidates")
        rows = await self._w.query(
            f"""
            select c.candidato_id as id, c.puntaje as score, c.ubigeo, u.distrito as district,
                c.estado as status, c.detectado_en as detected_at,
                a.nombre_completo as a_name, a.fecha_nacimiento as a_birth,
                a.documento_hash is not null as a_has_document, a.fuentes_origen as a_sources,
                b.nombre_completo as b_name, b.fecha_nacimiento as b_birth,
                b.documento_hash is not null as b_has_document, b.fuentes_origen as b_sources
            from {table} as c
            inner join {persona} as a on c.persona_sk_a = a.persona_sk
            inner join {persona} as b on c.persona_sk_b = b.persona_sk
            left join {ubigeo} as u on c.ubigeo = u.ubigeo
            order by c.puntaje desc, c.candidato_id
            limit $limit offset $offset
            """,
            {"limit": limit, "offset": offset},
        )
        total = await self._w.query(f"select count(*) as n from {table}")
        return rows, int(total[0]["n"])
