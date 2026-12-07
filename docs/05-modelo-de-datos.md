# 05 — Modelo de datos

Arquitectura de medallón sobre ADLS Gen2 con Delta Lake, gobernada por Unity Catalog. Las transformaciones se implementan con dbt.

> **Aviso:** las entidades y campos son una propuesta inicial basada en el pliego. Deben validarse con FONCODES contra el esquema real del SGP y los instrumentos de línea base y salida. Registrar las diferencias en `docs/SUPUESTOS.md`.

## 1. Catálogos y esquemas en Unity Catalog
```
foncodes_dev / foncodes_prod            (catálogo por entorno)
├── bronze                              (datos crudos, tal como llegan)
│   ├── sgp_*                           (tablas extraídas del SGP)
│   ├── excel_*                         (archivos Excel cargados)
│   └── correo_*                        (adjuntos procesados)
├── silver                              (depurados y estandarizados)
│   ├── dim_*  /  fact_*
│   └── quality_*                       (resultados de calidad)
└── gold                                (indicadores listos para consumo)
    └── ind_*  /  mart_*
```

### 1.1 Entorno local (DuckDB)
En local (target dbt `local`) se usa un archivo DuckDB con los mismos esquemas `bronze`, `silver` y `gold` y los mismos nombres de tabla. Bronze se llena con **datos sintéticos**: seeds generados por `dbt/scripts/generar_sinteticos.py` (determinista, versionado), nunca con datos reales. Los modelos leen bronze con la macro `bronze()`: el seed en local y `source()` en Databricks. Las macros de dbt específicas de un motor se escriben con `adapter.dispatch` para que el proyecto compile en DuckDB y en Databricks (ADR-0019).

Tablas bronze sintéticas (S-23): `sgp_usuarios`, `sgp_agentes`, `sgp_nucleos_ejecutores`, `sgp_proyectos`, `sgp_emprendimientos`, `sgp_desembolsos`, `excel_padron_participantes`, `excel_linea_base`, `excel_linea_salida`, `drive_seguimiento_emprendimientos`. Llegan en seis lotes de ingesta semanales con calidad variable.

## 2. Capa bronze
- Copia fiel de la fuente, sin transformar.
- Columnas técnicas obligatorias en toda tabla bronze:

| Columna | Tipo | Descripción |
|---|---|---|
| `_ingest_id` | string | Identificador de la ejecución de ingesta |
| `_ingest_ts` | timestamp | Momento de la ingesta |
| `_source_system` | string | `sgp`, `excel`, `drive`, `correo` |
| `_source_file` | string | Archivo o tabla de origen |
| `_row_hash` | string | Hash de la fila para detectar cambios |

## 3. Capa silver (entidades principales)

### 3.1 Dimensiones
| Tabla | Descripción | Clave | Campos clave (propuesta) |
|---|---|---|---|
| `dim_persona` | Usuarios y hogares (datos personales) | `persona_sk` | documento_hash, ubigeo, rol, fecha_registro |
| `dim_agente` | Agentes de campo | `agente_sk` | nombre, tipo, ubigeo, estado |
| `dim_nucleo_ejecutor` | Núcleos ejecutores | `nucleo_sk` | nombre, ubigeo, fecha_constitucion |
| `dim_proyecto` | Proyectos productivos | `proyecto_sk` | nombre, linea, tipo, monto, estado |
| `dim_emprendimiento` | Emprendimientos | `emprendimiento_sk` | linea, tipo, nivel_avance, proyecto_sk |
| `dim_portafolio` | Portafolios (desde 2022) | `portafolio_sk` | anio, nombre, fecha_inicio, fecha_fin |
| `dim_ubigeo` | Región, provincia, distrito | `ubigeo` | departamento, provincia, distrito |
| `dim_tiempo` | Calendario | `fecha` | anio, mes, trimestre |

### 3.2 Hechos
| Tabla | Descripción | Granularidad |
|---|---|---|
| `fact_linea_base` | Variables medidas al inicio | Una fila por emprendimiento, portafolio y variable |
| `fact_linea_salida` | Variables medidas al cierre | Una fila por emprendimiento, portafolio y variable |
| `fact_avance_emprendimiento` | Historial de nivel de avance | Una fila por emprendimiento y fecha |
| `fact_desembolso` | Transferencias y rendiciones | Una fila por desembolso |

### 3.3 Reglas de depuración (dbt)
- **Estandarización:** mayúsculas/minúsculas, tildes, espacios, formatos de fecha y de documento.
- **Deduplicación:** clave natural (documento o código) y, si falta, coincidencia aproximada (nombre y ubigeo y fecha de nacimiento) con puntaje de similitud.
- **Resolución de entidades:** tabla puente `bridge_entidad_fuente` que vincula cada registro de cada fuente con su entidad única y el método usado: `documento` (clave natural), `exacto` (sin documento, mismo nombre, fecha de nacimiento y ubigeo) o `unico` (sin resolver; puede generar un candidato a duplicado, S-25).
- **Seudonimización:** el documento de identidad se almacena como hash; el dato original solo en bronze con acceso restringido.
- **Armonización de variables:** diccionario `ref_variable_armonizada` que mapea variables de línea base y salida entre portafolios.

### 3.4 Tablas de calidad
| Tabla | Descripción |
|---|---|
| `quality_test_results` | Resultado por test de dbt, modelo y ejecución: `invocation_id`, `ejecutado_en`, `prueba`, `modelo`, `columna`, `estado` (pass/warn/fail/error), `severidad`, `fallas`, `mensaje`, `duracion_segundos`. La llenan los hooks del proyecto y se acumula entre ejecuciones |
| `quality_metrics` | Por tabla bronze, fuente y lote de ingesta (S-24): `filas`, `duplicados`, `filas_con_nulos`, `fuera_de_rango` y sus porcentajes, y `pct_completitud` |
| `quality_duplicate_candidates` | Pares `persona_sk_a`/`persona_sk_b` con `puntaje` (Levenshtein normalizado ≥ 0.85), `ubigeo`, `criterio`, `estado` (`pendiente`, `confirmado`, `descartado`) y `detectado_en` |

## 4. Capa gold (indicadores)

| Tabla | Descripción | Alimenta |
|---|---|---|
| `mart_emprendimientos_clasificacion` | Conteo y evolución por línea, tipo, nivel de avance, región y periodo | RF-18 |
| `mart_resultados_portafolio` | Línea base vs. salida por variable y portafolio | RF-19 |
| `ind_operativos` | Avance de ejecución, desembolsos, plazos y rendición | RF-20 |
| `ind_resultado` | Cambios medidos entre línea base y salida | RF-20 |
| `ref_indicador_definicion` | Nombre, fórmula, fuente, periodicidad y responsable de cada indicador (propuesta, S-27) | RF-20 |

`ind_operativos` e `ind_resultado` tienen una fila por indicador y portafolio, con `valor`, `unidad` y `fecha_corte` (variable `fecha_corte` de dbt, fija en la demo).

## 5. Pruebas de dbt obligatorias
- `unique` y `not_null` en todas las claves.
- `relationships` entre hechos y dimensiones.
- `accepted_values` en campos categóricos (línea, tipo, nivel de avance).
- Pruebas personalizadas: porcentaje de duplicados, rangos válidos y fechas coherentes.
- Severidad `warn` para calidad blanda y `error` para integridad.

## 6. Base propia del portal (PostgreSQL)
Solo guarda datos del portal, no datos analíticos.

```sql
-- Auditoría (RF-22, RF-23)
CREATE TABLE audit_event (
    id            BIGSERIAL PRIMARY KEY,
    occurred_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    user_oid      TEXT NOT NULL,          -- id de objeto en Entra ID
    user_email    TEXT,
    action        TEXT NOT NULL,          -- login, pipeline.run, data.view, report.export
    resource_type TEXT,
    resource_id   TEXT,
    details       JSONB,
    correlation_id TEXT
);
CREATE INDEX ON audit_event (occurred_at DESC);
CREATE INDEX ON audit_event (user_oid, occurred_at DESC);
CREATE INDEX ON audit_event (action, occurred_at DESC);
-- Inmutable (ADR-0017, RNF-09): un trigger rechaza UPDATE y el DELETE de eventos
-- con menos de 12 meses. Migración 0001 en backend/migrations (ADR-0016).

-- Caché de estado de pipelines (RNF-12, RNF-13, RNF-16)
CREATE TABLE pipeline_status_cache (
    pipeline_id   TEXT PRIMARY KEY,
    pipeline_name TEXT NOT NULL,
    source_name   TEXT NOT NULL,
    status        TEXT NOT NULL,          -- ok, warning, error, unknown
    running       BOOLEAN NOT NULL DEFAULT false,
    last_success  TIMESTAMPTZ,
    rows_loaded   BIGINT,
    last_error    TEXT,
    captured_at   TIMESTAMPTZ NOT NULL
);

-- Conexiones configurables (RF-24); sin secretos
CREATE TABLE connection_config (
    id            SERIAL PRIMARY KEY,
    platform      TEXT NOT NULL,          -- adf, databricks, unity_catalog, powerbi
    display_name  TEXT NOT NULL,
    base_url      TEXT NOT NULL,
    secret_ref    TEXT NOT NULL,          -- nombre del secreto en Key Vault
    enabled       BOOLEAN NOT NULL DEFAULT true
);

-- Tableros disponibles (RF-17)
CREATE TABLE dashboard_registry (     -- S-31
    id            TEXT PRIMARY KEY,       -- p. ej. clasificacion-emprendimientos
    title         TEXT NOT NULL,
    description   TEXT NOT NULL DEFAULT '',
    platform      TEXT NOT NULL CHECK (platform IN ('powerbi', 'databricks')),
    external_id   TEXT NOT NULL,          -- id del informe de Power BI o del dashboard
    allowed_roles TEXT[] NOT NULL,
    demo_report   TEXT,                   -- vista de demostración en modo mock (ADR-0010)
    position      INTEGER NOT NULL DEFAULT 0
);
```

## 7. Convenciones
- Nombres de tablas y columnas en `snake_case`, en español, sin tildes.
- Prefijos: `dim_`, `fact_`, `bridge_`, `ref_`, `mart_`, `ind_`, `quality_`.
- Toda tabla silver y gold lleva descripción y propietario en Unity Catalog.
- Columnas con datos personales etiquetadas como `sensible = true`.
