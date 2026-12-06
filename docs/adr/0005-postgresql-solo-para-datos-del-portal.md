# ADR-0005: PostgreSQL propio solo para datos del portal

- **Estado:** Aceptado
- **Fecha:** 2026-12-06
- **Requerimientos relacionados:** RF-22, RF-23, RNF-12, RNF-18

## Contexto
El portal necesita persistir auditoría, configuración y una caché de estados de pipelines.

## Decisión
El portal usa una base PostgreSQL propia solo para auditoría, configuración, registro de tableros y caché de estados. Los datos analíticos permanecen en Delta Lake (o en DuckDB en local).

## Consecuencias
- (+) No se duplican datos analíticos ni datos personales en el portal.
- (+) La auditoría queda bajo control del portal (RF-22, RNF-09).
- (−) Una base más que operar y respaldar (RNF-18).

## Alternativas consideradas
- Duplicar datos analíticos en el portal: contradice ADR-0001 y aumenta el riesgo de exposición.
