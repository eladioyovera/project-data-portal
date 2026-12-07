# ADR-0021: Catálogo mock generado desde los artefactos de dbt, y DuckDB servido en compose por un servicio dbt de una sola ejecución

- **Estado:** Aceptado
- **Fecha:** 2026-12-06
- **Requerimientos relacionados:** RF-09, RF-10, RF-11, RF-13, RF-14, RF-15, RNF-30, RNF-31, ADR-0009, ADR-0019

## Contexto
- El Mock de Unity Catalog de la fase 0 tenía tablas y linaje escritos a mano que ya no coinciden con el proyecto dbt de la fase 3. RF-14 en H1 pide un linaje «alineado al proyecto dbt».
- En modo mock, el módulo de calidad lee el archivo DuckDB que genera `dbt build --target local` (`LOCAL_DUCKDB_PATH`). En `docker compose` el backend no tiene ese archivo.
- La demo y la e2e deben levantarse con un solo `docker compose up --build`.

## Decisión
- **Catálogo mock desde dbt:** `dbt/scripts/exportar_catalogo.py` lee `manifest.json` y `catalog.json` (de `dbt docs generate`) y escribe `backend/app/integrations/catalog/mock_catalog.json`: tablas físicas de bronze, silver y gold con descripción, propietario (`meta.propietario`), columnas con tipo al estilo de Unity Catalog y etiqueta `sensible`, y aristas de linaje. Los modelos efímeros (staging) se colapsan: el linaje une directamente las tablas físicas que conectan. El nombre del catálogo es un marcador que el Mock reemplaza por `UC_CATALOG`. El archivo se versiona y la CI verifica que coincide con el proyecto dbt.
- **El Mock lee ese JSON** y conserva el contrato de `CatalogClient`.
- **Calificación de tablas:** `WarehouseClient.table(schema, name)` devuelve el nombre completo según el motor (`silver.x` en DuckDB, `<catálogo>.silver.x` en Databricks), para que las consultas de los módulos no dependan del entorno.
- **DuckDB en compose:** un servicio `dbt` (imagen propia desde `dbt/`) ejecuta `dbt build --target local` una sola vez y deja `foncodes_local.duckdb` en un volumen. El backend monta ese volumen en solo lectura, recibe `LOCAL_DUCKDB_PATH` y espera a que el servicio termine bien (`service_completed_successfully`). El backend nunca escribe en DuckDB.

## Consecuencias
- (+) Catálogo, linaje y calidad muestran exactamente el modelo de la fase 3; un cambio en dbt que no se exporte rompe la CI.
- (+) `docker compose up --build` deja la demo completa, con datos de calidad reales del build.
- (+) El backend no depende del código de dbt ni lo instala.
- (−) Un servicio y una imagen más; el primer arranque tarda lo que tarda `dbt build` (≈ 20 s).
- (−) El JSON del catálogo (≈ 100 KB) se versiona y hay que regenerarlo al cambiar modelos.

## Alternativas consideradas
- Que el Mock lea `manifest.json` en tiempo de ejecución: exigiría los artefactos de dbt dentro del contenedor del backend.
- Construir el DuckDB dentro de la imagen del backend (build multietapa): acopla la imagen del backend al proyecto dbt y obliga a ampliar su contexto de build a todo el repositorio.
- Mantener el Mock escrito a mano: se desalinea con cada cambio del modelo.
