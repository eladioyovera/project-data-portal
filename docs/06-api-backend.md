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
| POST | `/pipelines/{id}/run` | admin, data_engineer | RF-06 | Lanza una ejecución (202) |

Ejemplo de respuesta de `GET /pipelines`:
```json
{
  "items": [
    {
      "id": "pl_sgp_usuarios",
      "source": "SGP",
      "status": "ok",
      "last_success": "2026-12-05T14:30:00Z",
      "rows_loaded": 18432,
      "last_error": null,
      "captured_at": "2026-12-06T16:00:00Z"
    }
  ],
  "total": 1, "page": 1, "page_size": 50
}
```

### 3.3 Calidad
| Método | Ruta | Roles | RF | Descripción |
|---|---|---|---|---|
| GET | `/quality/tests` | admin, data_engineer, analyst | RF-09 | Resultados de tests dbt (filtros: modelo, estado, fecha) |
| GET | `/quality/metrics` | admin, data_engineer, analyst | RF-10 | Métricas por tabla y ejecución |
| GET | `/quality/duplicates` | admin, data_engineer | RF-11 | Candidatos a duplicado; datos personales enmascarados salvo para `data_engineer`, que genera `data.view_sensitive` |
| PATCH | `/quality/duplicates/{id}` | admin, data_engineer | RF-12 | Confirmar o descartar (`{"status":"confirmado"}`) |

### 3.4 Catálogo
| Método | Ruta | Roles | RF | Descripción |
|---|---|---|---|---|
| GET | `/catalog/tree` | Todos excepto viewer | RF-13 | Catálogos, esquemas y tablas |
| GET | `/catalog/tables/{full_name}` | Todos excepto viewer | RF-13, RF-16 | Metadatos, columnas y etiquetas |
| GET | `/catalog/tables/{full_name}/lineage` | Todos excepto viewer | RF-14 | Linaje aguas arriba y abajo |
| GET | `/catalog/search?q=` | Todos excepto viewer | RF-15 | Búsqueda de tablas y columnas |

### 3.5 Tableros y reportes
| Método | Ruta | Roles | RF | Descripción |
|---|---|---|---|---|
| GET | `/dashboards` | Todos | RF-17 | Tableros permitidos para el rol |
| GET | `/dashboards/{id}/embed` | Según `allowed_roles` | RF-17 | `embedUrl` y `embedToken` (Power BI) o enlace (Databricks). En modo mock responde `{"type": "demo"}` |
| GET | `/dashboards/{id}/demo-data` | Según `allowed_roles` | RF-18, RF-19 | **Solo con `INTEGRATIONS_MODE=mock`** (404 en real): series agregadas de la capa gold sintética para la vista de demostración (filtros: portafolio, región, periodo) |
| GET | `/indicators` | Todos | RF-20 | Definición de indicadores |
| POST | `/reports/export` | admin, analyst, viewer | RF-21 | Exporta (`format`: `xlsx`; `pdf` en H2, con filtros); `viewer` solo datos agregados sin columnas sensibles; registra auditoría |

### 3.6 Auditoría y administración
| Método | Ruta | Roles | RF | Descripción |
|---|---|---|---|---|
| GET | `/audit/events` | auditor, admin | RF-23 | Eventos con filtros (usuario, acción, fechas) |
| GET | `/admin/connections` | admin | RF-24 | Conexiones configuradas (sin secretos) |
| PUT | `/admin/connections/{id}` | admin | RF-24 | Actualiza una conexión |
| POST | `/ingest/upload` | admin, data_engineer | RF-25 | Carga un Excel y dispara su pipeline |

## 4. Eventos de auditoría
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
