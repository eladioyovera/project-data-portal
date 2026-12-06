# ADR-0006: Plan B liviano documentado

- **Estado:** Aceptado
- **Fecha:** 2026-12-06
- **Requerimientos relacionados:** RNF-31, RNF-32, R-05

## Contexto
Una entidad pública debe poder sostener el costo de la plataforma tras el piloto.

## Decisión
Se documenta y mantiene viable una alternativa liviana (PostgreSQL o DuckDB más dbt) para el caso en que el costo de Databricks no sea sostenible. El target dbt `local` sobre DuckDB (ADR-0009) sirve como prueba continua de esta alternativa.

## Consecuencias
- (+) Reduce el riesgo R-05 y el bloqueo con un proveedor.
- (−) El proyecto dbt debe evitar SQL exclusivo de Databricks o encapsularlo con `adapter.dispatch`.

## Alternativas consideradas
- Atarse a Databricks sin alternativa.
