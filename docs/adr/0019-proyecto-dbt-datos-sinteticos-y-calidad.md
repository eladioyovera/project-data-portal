# ADR-0019: Proyecto dbt con bronze sintético reproducible, resolución de entidades en SQL portable y resultados de calidad persistidos por dbt

- **Estado:** Aceptado
- **Fecha:** 2026-12-06
- **Requerimientos relacionados:** RF-09, RF-10, RF-11, RF-18, RF-19, RF-20, RNF-03, RNF-31, S-09, S-11, S-23 a S-27, ADR-0009

## Contexto
La fase 3 debe producir el modelo bronze → silver → gold del doc 05 con datos sintéticos, correr completo en DuckDB (`local`) y compilar para Databricks (`dev`). El portal lee los resultados (fase 4): pruebas de dbt por ejecución (RF-09), métricas de calidad con tendencia (RF-10) y candidatos a duplicado (RF-11). Fuerzas:
- No hay datos reales (S-11) ni esquema real del SGP (S-13): los datos sintéticos deben parecerse a los problemas descritos en el pliego (formatos mixtos, duplicados, campos no uniformes).
- En producción bronze lo llena ADF; en local no hay ADF.
- DuckDB y Spark SQL difieren en fechas, hash y expresiones regulares.
- RF-10 pide tendencia «entre ejecuciones» sin depender de que alguien haya corrido dbt varias veces.

## Decisión
- **Proyecto:** `dbt/` es un proyecto Python propio gestionado con `uv` (dbt-core, dbt-duckdb, dbt-databricks; `duckdb` fijado a la misma versión que el backend para que el archivo sea legible por él). `profiles.yml` versionado, sin secretos: todo por variables de entorno. Paquete `dbt_utils` para claves sustitutas y calendario.
- **Esquemas:** `bronze`, `silver` y `gold` con esos nombres exactos (macro `generate_schema_name`), en el archivo DuckDB en local y en el catálogo `foncodes_<entorno>` en Databricks.
- **Bronze sintético:** un generador determinista (`dbt/scripts/generar_sinteticos.py`, solo biblioteca estándar, semilla fija) escribe seeds CSV en `dbt/seeds/bronze/` con las columnas técnicas del doc 05 §2 y problemas inyectados a propósito (mayúsculas y tildes mezcladas, fechas en dos formatos, documentos con guiones o sin ceros, duplicados entre fuentes, valores fuera de rango). Los CSV se versionan y la CI verifica que el generador los reproduce byte a byte. Los datos llegan en varios **lotes de ingesta** (`_ingest_id`) con calidad variable.
- **Bronze como fuente:** los modelos leen bronze con la macro `bronze('<tabla>')`, que devuelve `ref()` al seed cuando `var('bronze_desde_seeds')` es verdadero (por defecto en DuckDB) y `source()` en otro caso. Así `dbt build` respeta el orden seed → modelo en local y en Databricks lee lo que deja ADF.
- **SQL portable:** staging e intermedios efímeros; las diferencias de motor se aíslan en macros con `adapter.dispatch` (`parse_fecha`, `hash_documento`, `regexp_reemplazar`). La similitud de nombres usa Levenshtein normalizado, disponible igual en ambos motores, para que el puntaje no cambie entre local y Databricks.
- **Seudonimización (RNF-03):** el documento se guarda en silver como SHA-256 con sal (`DBT_HASH_SALT`, obligatoria fuera de `local`). Nombre y fecha de nacimiento quedan en `dim_persona` etiquetados `sensible: true` en `meta`, para que el portal los enmascare (RF-11, RF-16).
- **Resolución de entidades:** clave natural = documento normalizado; sin documento, coincidencia exacta de nombre normalizado, fecha de nacimiento y ubigeo; lo que no resuelve queda como entidad propia y, si su similitud con otra entidad del mismo distrito y año de nacimiento es ≥ 0.85, genera un par en `quality_duplicate_candidates` con estado `pendiente`. `bridge_entidad_fuente` registra el método usado por registro.
- **Calidad:**
  - `quality_test_results`: una macro `on-run-end` inserta un registro por prueba (invocación, fecha, prueba, modelo, estado, fallas, severidad) en una tabla que crea si no existe. Se acumula entre ejecuciones (RF-09).
  - `quality_metrics`: modelo que calcula filas, duplicados por clave natural, nulos, fuera de rango y completitud por tabla bronze, fuente y **lote de ingesta**; la tendencia sale de los lotes (RF-10).
  - Severidad `error` para integridad (claves, relaciones) y `warn` para calidad blanda (duplicados, rangos), que con los datos sintéticos produce advertencias visibles a propósito.
- **CI:** job `dbt` con `dbt build --target local`, verificación del generador y compilación para `dev` sin conexión.

## Consecuencias
- (+) Demo y desarrollo reproducibles sin Azure; mismos nombres de tablas que en Databricks.
- (+) RF-09 a RF-11 tienen datos con problemas reales que mostrar, y tendencias sin estado previo.
- (+) Las macros aíslan el dialecto; el resto del SQL es común.
- (−) Los CSV sintéticos (≈ 1.3 MB) viven en el repositorio.
- (−) La resolución de entidades es deliberadamente simple (reglas y Levenshtein); un motor probabilístico se evaluará en H2 con datos reales.
- (−) `quality_test_results` se escribe desde un *hook*: si la ejecución se interrumpe antes del final, esa ejecución no queda registrada.

## Alternativas consideradas
- Paquete `dbt_artifacts` o `elementary`: más tablas y dependencias de las que el portal necesita; se puede adoptar en H2.
- Generar los datos en cada build sin versionarlos: más liviano, pero la demo dejaría de ser reproducible si cambia el generador o la versión de Python.
- Faker u otra librería de datos falsos: dependencia extra; con listas propias basta y se controla qué problemas se inyectan.
- Jaro-Winkler: nativo en DuckDB, pero no en Spark SQL; los puntajes diferirían entre motores.
