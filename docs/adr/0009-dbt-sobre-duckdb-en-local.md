# ADR-0009: dbt sobre DuckDB en local (target `local`)

- **Estado:** Aceptado
- **Fecha:** 2026-12-06
- **Requerimientos relacionados:** RNF-31, S-09

## Contexto
`dbt-databricks` requiere un workspace de Databricks. La demo H1 y el desarrollo diario no pueden depender de él.

## Decisión
El proyecto dbt tiene dos targets: `local` (dbt-duckdb, datos sintéticos) y `dev` (dbt-databricks). En modo mock, el backend lee los resultados de DuckDB (`LOCAL_DUCKDB_PATH`). Las macros específicas de un motor usan `adapter.dispatch`.

## Consecuencias
- (+) Desarrollo y demo sin Databricks; prueba el plan B (ADR-0006).
- (−) Diferencias de dialecto SQL que hay que vigilar compilando para ambos targets en CI.

## Alternativas consideradas
- Requerir Databricks también en desarrollo.
