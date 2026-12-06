# 04 — Arquitectura

## 1. Vista general

```mermaid
flowchart TB
    U["Usuarios FONCODES"] --> E["Microsoft Entra ID<br/>SSO y roles"]
    E --> F["Frontend web<br/>Next.js / React"]
    F --> B["Backend propio<br/>API REST"]

    subgraph FUENTES["Fuentes de datos"]
        S1["SGP"]
        S2["Excel y Drive"]
        S3["Correo"]
    end

    S1 --> ADF["Azure Data Factory<br/>Ingesta"]
    S2 --> ADF
    S3 --> ADF

    subgraph LAKE["ADLS Gen2 + Delta Lake"]
        BR["Bronze<br/>datos crudos"]
        SI["Silver<br/>datos depurados"]
        GO["Gold<br/>indicadores"]
    end

    ADF --> BR
    BR -->|"Databricks + dbt"| SI
    SI -->|"Databricks + dbt"| GO
    GO --> BI["Power BI y<br/>Databricks Dashboards"]

    UC["Unity Catalog<br/>Gobierno y linaje"] -.->|"gobierna"| LAKE

    B -.->|"lanza y monitorea"| ADF
    B -.->|"ejecuta jobs y tests dbt"| SI
    B -.->|"catálogo y permisos"| UC
    B -.->|"embebe tableros"| BI
```

Líneas continuas: flujo de datos. Líneas punteadas: control ejercido por el portal.

## 2. Componentes

### 2.1 Frontend (Next.js)
- App Router, TypeScript, renderizado híbrido (servidor para páginas, cliente para componentes interactivos).
- Autenticación OIDC (Authorization Code + PKCE) con `openid-client` y sesión en cookie cifrada con `iron-session` ([ADR-0015](adr/0015-oidc-con-openid-client-y-sesion-cifrada.md)). Con `AUTH_MODE=mock` se muestra un selector de usuario de prueba por rol (solo en local y test).
- **Solo consume el backend propio.** Nunca llama a ADF, Databricks ni Power BI. Las llamadas se hacen desde el servidor de Next.js, no desde el navegador ([ADR-0014](adr/0014-frontend-consume-backend-desde-servidor-nextjs.md)).
- Next.js 16 con `cacheComponents` (Partial Prerendering): los datos por petición van dentro de `<Suspense>`.
- Páginas: Inicio, Pipelines, Calidad, Catálogo, Tableros, Auditoría, Administración.
- **Modular** ([ADR-0011](adr/0011-monolito-modular-por-dominio.md)): `src/modules/<modulo>/` agrupa componentes, cliente de API tipado, hooks y la definición de navegación del módulo (ruta, etiqueta, roles). `src/app/` solo contiene rutas delgadas que montan componentes del módulo, y `src/shared/` el diseño, el layout, el cliente HTTP y la autenticación. El menú se construye desde el registro de módulos filtrado por rol. Las importaciones entre módulos se restringen con ESLint.
- Embebido de Power BI mediante `powerbi-client` con tokens de embebido emitidos por el backend.

### 2.2 Backend (FastAPI) — monolito modular
Ver [ADR-0011](adr/0011-monolito-modular-por-dominio.md) y [ADR-0012](adr/0012-fastapi-como-backend.md). Un módulo por dominio funcional:

| Módulo (`app/modules/…`) | Responsabilidad | Integraciones (puertos) | API pública usada por otros módulos |
|---|---|---|---|
| `auth` | Usuario actual (`/me`), mapeo de App Roles a roles | Entra ID (JWKS, vía `core/security`) | — |
| `pipelines` | Estado, historial y ejecución bajo demanda; caché de estados | `PipelineClient` (ADF, Databricks Jobs) | — |
| `calidad` | Resultados de tests dbt, métricas y duplicados | `WarehouseClient` (Databricks SQL / DuckDB) | — |
| `catalogo` | Catálogo, linaje, búsqueda y etiquetas sensibles | `CatalogClient` (Unity Catalog) | `columnas_sensibles(tabla)` |
| `tableros` | Registro de tableros, tokens de embebido, datos de demostración | `DashboardClient` (Power BI, Databricks Dashboards), `WarehouseClient` | — |
| `reportes` | Indicadores y exportación a Excel y PDF | `WarehouseClient` | — |
| `auditoria` | Registro y consulta de eventos | PostgreSQL | `registrar_evento(...)` |
| `admin` | Conexiones y configuración | PostgreSQL, Key Vault | — |
| `ingesta` | Carga manual de Excel (RF-25) | `StorageClient` (ADLS), `PipelineClient` | — |

Estructura interna fija de cada módulo:
```
app/modules/<modulo>/
├── __init__.py      # API pública del módulo (lo único importable desde fuera)
├── module.py        # registro: router, prefijo, roles, tareas periódicas
├── router.py        # endpoints HTTP (delgados)
├── service.py       # casos de uso
├── schemas.py       # modelos Pydantic de entrada y salida
├── repository.py    # persistencia propia (si aplica)
└── tests/
```

Reglas de dependencia (verificadas en CI con `import-linter` y con `backend/tests/module_boundaries.py`, un análisis AST que comprueba que un módulo solo use el `__init__` de otro):
- `modules/*` → `core`, `integrations/*/port.py` y la API pública (`__init__`) de otros módulos.
- `core` no importa `modules` ni adaptadores concretos.
- Los adaptadores concretos solo se importan en el punto de composición (`core/composition.py`).
- `main.py` registra los módulos listados en `ENABLED_MODULES` (por defecto, todos).
- `core/integrations.py` define el contenedor `Integrations` tipado por puertos; `core/composition.py` es el único que instancia adaptadores concretos.
- El módulo `salud` es la plantilla de referencia para crear módulos nuevos.

### 2.3 Capa de integraciones (patrón puerto-adaptador)
Ver [ADR-0003](adr/0003-integraciones-con-puertos-y-adaptadores.md). Cada plataforma externa se accede por una interfaz abstracta con dos implementaciones, en `backend/app/integrations/<plataforma>/` (`port.py`, `mock.py`, `real.py`):

```python
# backend/app/integrations/pipelines/port.py
class PipelineClient(Protocol):
    async def list_pipelines(self) -> list[PipelineInfo]: ...
    async def get_runs(self, pipeline_id: str, limit: int) -> list[RunInfo]: ...
    async def trigger(self, pipeline_id: str, params: dict) -> RunInfo: ...
```

- `AdfPipelineClient` (real) y `MockPipelineClient` (desarrollo y tests).
- Lo mismo para `DatabricksClient`, `UnityCatalogClient` y `PowerBIClient`.
- La implementación se elige con la variable `INTEGRATIONS_MODE=mock|real`.
- La autenticación es independiente: `AUTH_MODE=mock|entra`. Así se puede probar Entra ID real con integraciones simuladas, y el modo simulado de login nunca se activa por arrastre en un entorno real.
- En modo mock, los clientes de calidad, indicadores y tableros leen los resultados del proyecto dbt sobre DuckDB (`LOCAL_DUCKDB_PATH`), para que la demo muestre datos coherentes de punta a punta.

### 2.4 Plataformas de datos
| Plataforma | Rol | Notas |
|---|---|---|
| Azure Data Factory | Extrae de SGP, Excel, Drive y correo hacia la zona bronze | Pipelines parametrizados por fuente |
| ADLS Gen2 + Delta Lake | Almacenamiento físico por capas | Contenedores `bronze`, `silver`, `gold` |
| Unity Catalog | Gobierno: permisos, linaje, metadatos | **No almacena datos**; gobierna las tablas Delta |
| Databricks + dbt | Transformación bronze, silver y gold, y tests de calidad | Tarea dbt en Databricks Workflows. En local, el mismo proyecto dbt corre con `dbt-duckdb` (target `local`) |
| Power BI y Databricks Dashboards | Visualización | Power BI para reportes exportables |

## 3. Flujos clave

### 3.1 Inicio de sesión
```mermaid
sequenceDiagram
    participant U as Usuario
    participant F as Frontend
    participant E as Entra ID
    participant B as Backend
    U->>F: Abre el portal
    F->>E: Redirige para autenticación (OIDC)
    E-->>F: Código y luego token de acceso con grupos
    F->>B: Petición con Bearer token
    B->>B: Valida firma, audiencia y rol
    B-->>F: Datos autorizados
```

Detalle de la implementación (ADR-0015):
1. Sin cookie de sesión, `proxy.ts` redirige a `/login?returnTo=…` (comprobación optimista).
2. `GET /auth/login` construye la URL de autorización con PKCE, `state` y `nonce` (guardados en una cookie cifrada de 10 minutos) y redirige a Entra ID.
3. `GET /auth/callback` valida `state`, `nonce` y PKCE, canjea el código por el token de acceso de la API y lo guarda en la cookie de sesión cifrada (`httpOnly`, `sameSite=lax`).
4. El servidor de Next.js llama a `GET /api/v1/me` con el token para obtener usuario y roles, y arma el menú. Si el backend responde 401, `GET /auth/expirada` limpia la sesión y reinicia el login; si responde 403, se muestra `/sin-acceso`.
5. `POST /auth/logout` borra la sesión y cierra la sesión de Entra ID (end session).

Con `AUTH_MODE=mock`, los pasos 2 y 3 se reemplazan por el selector de usuarios de prueba de `/login`; el resto del flujo es idéntico.

### 3.2 Lanzar un pipeline bajo demanda
```mermaid
sequenceDiagram
    participant U as Usuario
    participant B as Backend
    participant A as Auditoría
    participant D as ADF
    U->>B: POST /pipelines/{id}/run
    B->>B: Verifica rol (admin o ingeniero)
    B->>D: createRun
    D-->>B: runId
    B->>A: Registra evento
    B-->>U: 202 con runId
    U->>B: GET /pipelines/{id}/runs/{runId}
    B->>D: Consulta estado
    D-->>B: En curso, éxito o fallo
    B-->>U: Estado actual
```

### 3.3 Embebido de un tablero de Power BI
1. El frontend solicita `GET /dashboards/{id}/embed`.
2. El backend verifica el rol y solicita a Power BI un token de embebido con alcance mínimo.
3. El backend responde con `embedUrl`, `embedToken` y tiempo de expiración.
4. El frontend renderiza con `powerbi-client` y renueva el token antes de que venza.

## 4. Seguridad
- **Autenticación:** tokens JWT de Entra ID validados contra las claves públicas (JWKS) del tenant.
- **Autorización:** roles tomados del claim `roles` (App Roles de Entra ID, asignados a grupos), y no del claim `groups`, que se omite cuando un usuario pertenece a más de 200 grupos; decorador `require_role` en cada endpoint.
- **Identidades de servicio:** el backend usa un Service Principal con permisos mínimos sobre ADF, Databricks, Unity Catalog y Power BI.
- **Secretos:** Azure Key Vault o variables de entorno; nunca en código.
- **Datos personales:** columnas sensibles etiquetadas en Unity Catalog; las vistas para roles sin permiso exponen datos enmascarados.
- **Auditoría:** cada acción sensible genera un evento antes de devolver la respuesta.

## 5. Despliegue
| Entorno | Descripción |
|---|---|
| Local | `docker compose` con frontend, backend, PostgreSQL, mocks de integraciones y DuckDB con datos sintéticos (generados por `dbt build --target local`). Es el entorno de la demo H1 |
| Desarrollo | Azure: Container Apps (o App Service) y recursos de datos reducidos |
| Piloto | Azure con workspace de Databricks y ADF dedicados al alcance del piloto |

Infraestructura como código en `infra/` (Terraform o Bicep). CI/CD con GitHub Actions: lint, tests, construcción de imágenes y despliegue.

## 6. Decisiones de arquitectura
Las decisiones se registran como ADR en [`docs/adr/`](adr/README.md) (proceso en [ADR-0000](adr/0000-registrar-decisiones-con-adr.md)). Resumen:

| ADR | Decisión |
|---|---|
| [0000](adr/0000-registrar-decisiones-con-adr.md) | Registrar las decisiones de arquitectura con ADR |
| [0001](adr/0001-portal-como-capa-de-control-delgada.md) | Portal como capa de control delgada |
| [0002](adr/0002-frontend-solo-habla-con-backend.md) | El frontend solo habla con el backend propio |
| [0003](adr/0003-integraciones-con-puertos-y-adaptadores.md) | Integraciones detrás de puertos con adaptadores Mock y Real |
| [0004](adr/0004-unity-catalog-gobierno-adls-almacenamiento.md) | Unity Catalog como gobierno y ADLS Gen2 como almacenamiento |
| [0005](adr/0005-postgresql-solo-para-datos-del-portal.md) | PostgreSQL propio solo para datos del portal |
| [0006](adr/0006-plan-b-liviano.md) | Plan B liviano documentado |
| [0007](adr/0007-roles-por-app-roles-de-entra-id.md) | Roles por App Roles de Entra ID |
| [0008](adr/0008-auth-mode-separado-de-integrations-mode.md) | `AUTH_MODE` separado de `INTEGRATIONS_MODE` |
| [0009](adr/0009-dbt-sobre-duckdb-en-local.md) | dbt sobre DuckDB en local |
| [0010](adr/0010-vista-de-demostracion-de-tableros-en-mock.md) | Vista de demostración de tableros en modo mock |
| [0011](adr/0011-monolito-modular-por-dominio.md) | Monolito modular organizado por dominio |
| [0012](adr/0012-fastapi-como-backend.md) | FastAPI como framework del backend |
| [0013](adr/0013-monorepo.md) | Monorepo con frontend, backend, dbt e infraestructura |
| [0014](adr/0014-frontend-consume-backend-desde-servidor-nextjs.md) | El frontend consume el backend desde el servidor de Next.js (BFF) |
| [0015](adr/0015-oidc-con-openid-client-y-sesion-cifrada.md) | OIDC con `openid-client` y sesión en cookie cifrada (sin Auth.js) |
| [0016](adr/0016-persistencia-por-modulo-con-alembic.md) | Persistencia por módulo con SQLAlchemy Core, Alembic y repositorios |
| [0017](adr/0017-auditoria-fail-closed-e-inmutable.md) | Auditoría *fail-closed* e inmutable en base de datos |
