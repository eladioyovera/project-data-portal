# 06 — API del backend

Base: `/api/v1`. Autenticación: `Authorization: Bearer <token de Entra ID>`. Respuestas en JSON. La documentación OpenAPI se publica en `/docs`.

## 1. Convenciones
- Errores con formato uniforme:
```json
{ "error": { "code": "FORBIDDEN", "message": "Rol insuficiente", "correlation_id": "..." } }
```
- Paginación: `?page=1&page_size=50`; respuesta con `items`, `total`, `page`, `page_size`.
- Fechas en ISO 8601 (UTC).
- Códigos: 200, 201, 202 (acción asíncrona aceptada), 400, 401, 403, 404, 409, 429, 502 (plataforma externa no disponible).

## 2. Autenticación y roles
- Todos los endpoints exigen `Authorization: Bearer <token>` salvo los marcados como **Público**. Los módulos son seguros por defecto: sus routers exigen autenticación y cada endpoint añade `require_role(...)` (ADR-0015).
- Sin token, con un esquema distinto de `Bearer` o con token inválido o expirado: **401** con cabecera `WWW-Authenticate: Bearer`.
- Token válido pero sin ningún rol del portal: **403**. Rol insuficiente para el endpoint: **403** (`"Rol insuficiente"`).
- `AUTH_MODE=entra`: se valida la firma RS256 contra las claves públicas (JWKS) del tenant, `aud` (`ENTRA_AUDIENCE` o `ENTRA_CLIENT_ID`), `iss` (v1 o v2 del tenant), `exp`, `nbf` y la presencia de `oid`.
- `AUTH_MODE=mock` (solo local y test): se aceptan tokens `mock.<id>` de los usuarios de prueba de `/auth/mock-users`.

### Roles
`admin`, `data_engineer`, `analyst`, `viewer`, `auditor`.

Se obtienen del claim `roles` del token (App Roles de Entra ID) con esta correspondencia: `portal.admin` → `admin`, `portal.data_engineer` → `data_engineer`, `portal.analyst` → `analyst`, `portal.viewer` → `viewer`, `portal.auditor` → `auditor`. Un usuario sin ninguno de estos roles recibe 403. El data steward usa el rol `data_engineer`.

## 3. Endpoints

### 3.1 Sesión y salud
| Método | Ruta | Roles | RF | Descripción |
|---|---|---|---|---|
| GET | `/me` | Todos | RF-01, RF-02 | Usuario actual y sus roles: `{"oid", "name", "email", "roles": ["admin", …]}`. Módulo `auth` |
| POST | `/auth/session` | Todos con al menos un rol | RF-22 | Registra `auth.login`; el frontend lo llama tras el login antes de crear la sesión. 204; 503 `AUDIT_UNAVAILABLE` si no se puede auditar, y entonces no se concede el acceso (ADR-0017, S-18) |
| GET | `/auth/mock-users` | Público, solo `AUTH_MODE=mock` (404 en otro caso) | RF-01 | Usuarios de prueba para el login simulado: `[{"id", "name", "roles"}]` (ADR-0015) |
| GET | `/health` | Público | RNF-26 | Estado del servicio y de cada dependencia (`database`, `pipelines`, `warehouse`, `catalog`, `dashboards`): `ok` o `degraded` (RNF-16). Módulo `salud` |

Además, fuera de `/api/v1`: `GET /health` (liveness para Docker y orquestadores, responde `{"status":"ok"}`), `GET /docs` (Swagger UI) y `GET /openapi.json` (RNF-22).

Todas las respuestas incluyen la cabecera `X-Correlation-ID` (RNF-24); si la petición la trae con un valor válido (alfanumérico, `-` o `_`, máximo 64 caracteres), se reutiliza.

Ejemplo de respuesta de `GET /api/v1/health`:
```json
{
  "status": "ok",
  "version": "0.1.0",
  "environment": "local",
  "integrations_mode": "mock",
  "auth_mode": "mock",
  "modules": ["salud"],
  "checks": {"database": "ok", "pipelines": "ok", "warehouse": "ok", "catalog": "ok", "dashboards": "ok"}
}
```

### 3.2 Pipelines
| Método | Ruta | Roles | RF | Descripción |
|---|---|---|---|---|
| GET | `/pipelines` | admin, data_engineer, analyst | RF-04 | Lista pipelines con semáforo por fuente |
| GET | `/pipelines/{id}` | admin, data_engineer | RF-04 | Detalle y último estado |
| GET | `/pipelines/{id}/runs` | admin, data_engineer | RF-05 | Historial de ejecuciones |
| GET | `/pipelines/{id}/runs/{run_id}` | admin, data_engineer | RF-07 | Estado y errores de una ejecución |
| POST | `/pipelines/{id}/run` | admin, data_engineer | RF-06 | Lanza una ejecución (202, cuerpo `RunItem`). Cuerpo opcional `{"parameters": {...}}`: hasta 20 claves `^[A-Za-z_][A-Za-z0-9_]{0,63}$` con valores escalares. Registra `pipeline.run` **antes** de lanzar; si no puede, 503 `AUDIT_UNAVAILABLE` y no se lanza (ADR-0017) |

Notas (módulo `pipelines`):
- `GET /pipelines` lee `pipeline_status_cache`, que una tarea periódica actualiza cada `PIPELINE_STATUS_REFRESH_SECONDS` (30 s; RNF-12, RNF-13). Si la caché está vacía se calcula y guarda; si PostgreSQL no responde se calcula en vivo desde la plataforma (RNF-16). `stale: true` indica que la captura tiene más de dos ciclos.
- Semáforo (S-19): `error` si la última ejecución terminada falló; `warning` si fue cancelada o el último éxito supera `PIPELINE_STALE_HOURS`; `ok` en otro caso; `unknown` sin ejecuciones terminadas. `running` marca una ejecución en curso sin cambiar el color.
- `GET /pipelines/{id}/runs` está paginado (`page`, `page_size`), más reciente primero, sobre las últimas 100 ejecuciones.
- `RunItem`: `{"run_id", "pipeline_id", "status": "queued|in_progress|succeeded|failed|cancelled", "started_at", "ended_at", "duration_seconds", "rows_loaded", "error": {"activity", "message"} | null}`.

Ejemplo de respuesta de `GET /pipelines`:
```json
{
  "items": [
    {
      "id": "pl_sgp_usuarios",
      "name": "SGP - Usuarios y hogares",
      "source": "SGP",
      "status": "ok",
      "running": false,
      "last_success": "2026-12-05T14:30:00Z",
      "rows_loaded": 18432,
      "last_error": null,
      "captured_at": "2026-12-06T16:00:00Z",
      "stale": false
    }
  ],
  "total": 1, "page": 1, "page_size": 50
}
```

### 3.3 Calidad
| Método | Ruta | Roles | RF | Descripción |
|---|---|---|---|---|
| GET | `/quality/runs` | admin, data_engineer, analyst | RF-09 | Últimas 20 ejecuciones de dbt con totales por estado (S-30) |
| GET | `/quality/tests` | admin, data_engineer, analyst | RF-09 | Pruebas de una ejecución, paginadas (filtros: `invocation_id`, que por defecto es la última; `status`; `model`) |
| GET | `/quality/metrics` | admin, data_engineer, analyst | RF-10 | Métricas por tabla en el último lote, con la tendencia de los 6 últimos lotes |
| GET | `/quality/duplicates` | admin, data_engineer | RF-11 | Candidatos a duplicado, paginados y **enmascarados por defecto**. Con `revelar=true` (solo `data_engineer`; otro rol recibe 403) se devuelven sin máscara tras registrar `data.view_sensitive` (ADR-0020, S-28) |
| PATCH | `/quality/duplicates/{id}` | admin, data_engineer | RF-12 | Confirmar o descartar (`{"status":"confirmado"}`) |

Notas (módulo `calidad`):
- Lee del almacén (`WarehouseClient`) las tablas que escribe dbt: `silver.quality_test_results`, `silver.quality_metrics`, `silver.quality_duplicate_candidates` con `dim_persona` y `dim_ubigeo` (ADR-0019). En modo mock es el DuckDB del servicio `dbt` de compose (ADR-0021). Si el almacén no responde, 502 `EXTERNAL_PLATFORM_UNAVAILABLE` sin detalles del motor.
- `TestPage`: `{"items": [{"test", "model", "column", "status": "pass|warn|fail|error|skipped", "severity", "failures", "message", "duration_seconds"}], "total", "page", "page_size", "run": RunSummary | null, "models": [...]}`; fallas y errores primero. `RunSummary`: `{"invocation_id", "executed_at", "total", "passed", "warnings", "failed"}`.
- `TableMetrics`: `{"table", "source", "latest": Metric, "trend": [Metric]}`, con `Metric` = `{"ingest_id", "ingest_ts", "rows", "duplicates", "rows_with_nulls", "out_of_range", "pct_duplicates", "pct_nulls", "pct_out_of_range", "pct_completeness"}`.
- `DuplicatePage`: `{"items": [{"id", "score", "ubigeo", "district", "status", "detected_at", "person_a": PersonView, "person_b": PersonView}], "total", "page", "page_size", "masked", "can_reveal"}`. `PersonView`: `{"name", "birth", "has_document", "sources"}`. Enmascarado: iniciales de cada palabra (`Q••• M••• R•••`) y solo el año de nacimiento. El evento de auditoría guarda página y cantidad de registros, nunca los valores. Si la auditoría falla, 503 y no se devuelven datos.

### 3.4 Catálogo
| Método | Ruta | Roles | RF | Descripción |
|---|---|---|---|---|
| GET | `/catalog/tree` | Todos excepto viewer | RF-13 | Catálogos, esquemas y tablas |
| GET | `/catalog/tables/{full_name}` | Todos excepto viewer | RF-13, RF-16 | Metadatos, columnas y etiquetas |
| GET | `/catalog/tables/{full_name}/lineage` | Todos excepto viewer | RF-14 | Linaje aguas arriba y abajo |
| GET | `/catalog/search?q=` | Todos excepto viewer | RF-15 | Búsqueda de tablas y columnas (2 a 100 caracteres; sin distinguir tildes ni mayúsculas; hasta 20 resultados) |

Notas (módulo `catalogo`):
- Solo metadatos, nunca valores: ver el catálogo no genera `data.view_sensitive` (ADR-0020, S-06, S-29). En modo mock, el catálogo se genera desde los artefactos de dbt (`dbt/scripts/exportar_catalogo.py`, ADR-0021).
- `full_name` es `catalogo.esquema.tabla` (cada parte `[A-Za-z0-9_]`); otro formato devuelve 400 y una tabla inexistente, 404.
- `TableDetail`: `{"full_name", "name", "catalog", "schema_name", "description", "owner", "has_sensitive_columns", "columns": [{"name", "data_type", "description", "sensitive", "restricted"}]}`. `restricted` es `true` en las columnas sensibles para todo rol distinto de `data_engineer`.
- `Lineage`: `{"table", "nodes": [{"full_name", "name", "schema_name", "level"}], "edges": [{"source", "target"}]}`. `level` < 0 aguas arriba, 0 la tabla consultada, > 0 aguas abajo; es el camino más largo, así cada arista avanza al menos un nivel. Los modelos efímeros de dbt no aparecen: el linaje une las tablas físicas.
- `SearchResult`: `{"full_name", "name", "schema_name", "description", "matched_columns"}`; primero las tablas cuyo nombre coincide.

### 3.5 Tableros y reportes
| Método | Ruta | Roles | RF | Descripción |
|---|---|---|---|---|
| GET | `/dashboards` | Todos | RF-17 | Tableros permitidos para el rol |
| GET | `/dashboards/{id}/embed` | Según `allowed_roles` | RF-17 | `embedUrl` y `embedToken` (Power BI) o enlace (Databricks). En modo mock responde `{"type": "demo"}` |
| GET | `/dashboards/{id}/demo-data` | Según `allowed_roles` | RF-18, RF-19 | **Solo con `INTEGRATIONS_MODE=mock`** (404 en real): series agregadas de la capa gold sintética para la vista de demostración (filtros: portafolio, región, periodo) |
| GET | `/indicators` | Todos | RF-20 | Definición de indicadores |
| POST | `/reports/export` | admin, analyst, viewer | RF-21 | Exporta un reporte de gold a Excel con los filtros de la vista (ADR-0022). Cuerpo `{"report": "clasificacion|resultados|indicadores", "format": "xlsx", "filters": {...}}`; `pdf` en H2. Registra `report.export` **antes** de entregar el archivo; si no puede, 503 `AUDIT_UNAVAILABLE`. Más de 50 000 filas: 422 `REPORT_TOO_LARGE` |

Notas (módulos `tableros` y `reportes`):
- Los tableros salen de `dashboard_registry` (PostgreSQL, migración 0002, S-31): `GET /dashboards` lista solo los permitidos al rol (`allowed_roles`, S-32). Un tablero que no existe o que el rol no tiene responde 404 en todos sus endpoints, para no revelar cuáles hay.
- Filtros (`GoldFilters`, S-33): `portafolio` (año), `departamento` (la región, en mayúsculas), `desde` y `hasta` (meses `AAAAMM`, ambos incluidos). Un valor fuera de formato devuelve 400. Los reportes `resultados` e `indicadores` solo usan `portafolio`; la auditoría registra solo los filtros aplicados.
- `demo-data` de `clasificacion-emprendimientos`: `{"kind": "clasificacion", "filters", "options": {"portafolios", "departamentos", "mes_min", "mes_max"}, "corte", "total", "por_nivel", "por_linea", "por_tipo": [{"label", "value"}], "linea_por_nivel": [{"linea", "nivel", "value"}], "evolucion": [{"anio_mes", "nivel", "value"}]}`. Los totales son el estado al mes `corte` (el último del periodo), no la suma de meses.
- `demo-data` de `resultados-portafolio`: `{"kind": "resultados", "filters", "options", "variables": [{"portafolio", "variable_codigo", "variable_nombre", "unidad", "emprendimientos", "promedio_base", "promedio_salida", "cambio_absoluto", "cambio_porcentual"}], "indicadores": [Indicator]}` con los indicadores de resultado.
- `Indicator`: `{"codigo", "nombre", "tipo": "operativo|resultado", "formula", "fuente", "periodicidad", "responsable", "unidad", "valores": [{"portafolio", "valor", "numerador", "denominador", "emprendimientos", "fecha_corte"}]}`. `GET /indicators?portafolio=` filtra los valores.
- El Excel trae la hoja «Datos» y la hoja «Acerca de» (reporte, fuente, filtros, filas, quién y cuándo). Los textos que empiezan por `=`, `+`, `-`, `@`, tabulador o retorno de carro llevan un apóstrofo delante. El frontend lo descarga por su Route Handler `POST /tableros/exportar`.

### 3.6 Auditoría y administración
| Método | Ruta | Roles | RF | Descripción |
|---|---|---|---|---|
| GET | `/audit/events` | auditor, admin | RF-23 | Eventos paginados, más reciente primero. Filtros `user_oid`, `user_email` (exacto, sin distinguir mayúsculas), `action`, `desde` (incluido) y `hasta` (excluido), en ISO 8601. No existen PUT, PATCH ni DELETE (RF-22) |
| GET | `/admin/connections` | admin | RF-24 | Conexiones configuradas (sin secretos) |
| PUT | `/admin/connections/{id}` | admin | RF-24 | Actualiza una conexión |
| POST | `/ingest/upload` | admin, data_engineer | RF-25 | Carga un Excel y dispara su pipeline |

## 4. Eventos de auditoría
Los registra `AuditLogger.registrar(...)`, la API pública del módulo `auditoria` (ADR-0017). El evento se escribe **antes** de la acción (fail-closed: 503 `AUDIT_UNAVAILABLE` si no se puede), lleva el `correlation_id` de la petición y es inmutable en PostgreSQL (trigger que rechaza UPDATE y DELETE de eventos con menos de 12 meses; RNF-09).

| `action` | Se registra cuando |
|---|---|
| `auth.login` | El usuario inicia sesión |
| `pipeline.run` | Se lanza un pipeline |
| `data.view_sensitive` | Una respuesta devuelve valores de columnas sensibles sin enmascarar (no aplica a ver metadatos del catálogo) |
| `report.export` | Se exporta un reporte |
| `admin.connection_update` | Se modifica una conexión |
| `quality.duplicate_decision` | Se confirma o descarta un duplicado |

## 5. Variables de entorno (`.env.example`)
El archivo de referencia completo es `/.env.example`. En `.env`, los comentarios van en líneas propias: Docker Compose toma como valor un comentario escrito en la misma línea que una variable vacía.
```bash
# Entorno
ENVIRONMENT=local               # local | test | dev | pilot | prod

# Modo de integraciones
INTEGRATIONS_MODE=mock          # mock | real
MOCK_RUN_DURATION_SECONDS=8     # duración simulada de una ejecución en modo mock
ENABLED_MODULES=                # módulos del backend habilitados (vacío = todos)
LOCAL_DUCKDB_PATH=./dbt/target/foncodes_local.duckdb   # solo en modo mock

# Autenticación
AUTH_MODE=mock                  # mock | entra   (mock solo con ENVIRONMENT=local|test)

# Entra ID (roles por App Roles: portal.admin, portal.data_engineer,
# portal.analyst, portal.viewer, portal.auditor)
ENTRA_TENANT_ID=
ENTRA_CLIENT_ID=
ENTRA_AUDIENCE=

# Service Principal del backend
AZURE_SP_CLIENT_ID=
AZURE_SP_CLIENT_SECRET=         # preferir Key Vault
KEY_VAULT_URL=

# Azure Data Factory
ADF_SUBSCRIPTION_ID=
ADF_RESOURCE_GROUP=
ADF_FACTORY_NAME=

# Databricks
DATABRICKS_HOST=
DATABRICKS_WAREHOUSE_ID=
DATABRICKS_DBT_JOB_ID=

# Unity Catalog
UC_CATALOG=foncodes_dev

# Power BI
POWERBI_WORKSPACE_ID=

# Base propia
DATABASE_URL=postgresql+asyncpg://portal:portal@localhost:5442/portal

# Pipelines (módulo pipelines)
PIPELINE_STATUS_REFRESH_SECONDS=30         # caché del semáforo (RNF-13, máximo 60)
PIPELINE_STALE_HOURS=26                    # horas sin éxito para pasar a ámbar (S-19)
PERIODIC_TASKS_ENABLED=true                # tareas periódicas de los módulos

# Frontend (servidor de Next.js, ADR-0014, ADR-0015)
BACKEND_URL=http://localhost:8000
CORS_ORIGINS=http://localhost:3000
APP_BASE_URL=http://localhost:3000         # URL pública (redirecciones OIDC)
SESSION_SECRET=                            # >= 32 caracteres; Key Vault fuera de local
ENTRA_FRONTEND_CLIENT_ID=                  # cliente confidencial que inicia sesión
ENTRA_FRONTEND_CLIENT_SECRET=
ENTRA_API_SCOPE=                           # p. ej. api://portal-datos/access_as_user
```

## 6. Pruebas de contrato
Para cada interfaz de `integrations/`, un conjunto de pruebas parametrizado que se ejecuta contra `Mock` en CI y, opcionalmente, contra `Real` en un entorno de desarrollo con credenciales de prueba.
