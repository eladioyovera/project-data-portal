# ADR-0013: Monorepo con frontend, backend, dbt e infraestructura

- **Estado:** Aceptado
- **Fecha:** 2026-12-06
- **Requerimientos relacionados:** RNF-30

## Contexto
El portal tiene cuatro piezas que evolucionan juntas (contratos de API, modelos dbt que alimentan endpoints, configuración de despliegue).

## Decisión
Un único repositorio (`project-data-portal` en GitHub) con `frontend/`, `backend/`, `dbt/`, `infra/` y `docs/`. CI con GitHub Actions y trabajos separados por carpeta (filtros por ruta). Flujo de trabajo: ramas por fase o funcionalidad (`feat/RF-04-semaforo-pipelines`), commits en español con formato `tipo(ID): descripción`, y push y pull requests hechos manualmente por el responsable del repositorio.

## Consecuencias
- (+) Cambios atómicos entre capas; una sola fuente de verdad documental.
- (−) La CI debe filtrar por ruta para no ejecutarlo todo en cada cambio.

## Alternativas consideradas
- Un repositorio por pieza: coordinación de versiones innecesaria en esta etapa.
