# dbt — modelo de datos de Dark

Bronze → silver → gold del doc 05, con dos targets (ADR-0009, ADR-0019):

| Target | Motor | Bronze |
|---|---|---|
| `local` (por defecto) | DuckDB, archivo `foncodes_local.duckdb` | Seeds sintéticos de `seeds/bronze/` |
| `dev` | Databricks (`foncodes_dev`) | Tablas que carga ADF (`source('bronze', …)`) |

```bash
cd dbt
uv sync
export DBT_PROFILES_DIR=.
uv run dbt deps
uv run dbt build --target local          # ≈ 15 s: seeds, modelos, pruebas y unit tests
DBT_HASH_SALT=… uv run dbt compile --target dev --no-populate-cache   # sin conexión
```

El backend lee el resultado en modo mock con `LOCAL_DUCKDB_PATH=../dbt/foncodes_local.duckdb`.

## Datos sintéticos
`scripts/generar_sinteticos.py` genera los CSV de `seeds/bronze/` y los de referencia
(`ref_ubigeo`, `ref_variable_armonizada`) de forma determinista. **No editar los CSV a mano**:
cambie el generador y ejecute `uv run python scripts/generar_sinteticos.py`. La CI verifica con
`--check` que los CSV coinciden con el generador. Ningún dato es real (S-11).

Los problemas inyectados a propósito (formatos, duplicados, nulos, fuera de rango, lotes de
calidad variable) hacen que el build termine con **4 advertencias esperadas** (`WARN`): son las
que el portal muestra en calidad (RF-09, RF-10).

## Catálogo mock del backend
El Mock de Unity Catalog del backend se genera desde este proyecto (ADR-0021): descripciones,
propietarios (`meta.propietario`), columnas con su etiqueta `sensible` y linaje entre tablas
físicas. Después de cambiar modelos, fuentes o su documentación:

```bash
uv run dbt docs generate --target local
uv run python scripts/exportar_catalogo.py   # escribe backend/app/integrations/catalog/mock_catalog.json
```

La CI ejecuta `--check` y falla si el JSON no coincide con el proyecto.

## Estructura
- `models/staging/`: estandarización por fuente (efímeros, no crean tablas).
- `models/silver/`: dimensiones, hechos, `bridge_entidad_fuente`, `quality_metrics`,
  `quality_duplicate_candidates`. `silver.quality_test_results` la llenan los hooks del proyecto.
- `models/gold/`: `mart_emprendimientos_clasificacion`, `mart_resultados_portafolio`,
  `ind_operativos`, `ind_resultado`; definiciones en `ref_indicador_definicion`.
- `macros/portabilidad/`: diferencias entre DuckDB y Spark SQL (`adapter.dispatch`).
- `tests/generic/`: `fechas_coherentes`, `porcentaje_maximo`.

## Reglas
- SQL portable: lo específico de un motor va en una macro con `adapter.dispatch`. En Spark SQL la
  barra invertida escapa caracteres en los literales: evitarla en patrones de expresiones regulares.
- Columnas con datos personales: `config: {meta: {sensible: true}}`. El documento solo como hash
  con sal (`DBT_HASH_SALT`, obligatoria fuera de `local`).
- Pruebas: `error` para integridad (claves, relaciones, categorías) y `warn` para calidad blanda.
