# Registro de decisiones de arquitectura (ADR)

Proceso definido en [ADR-0000](0000-registrar-decisiones-con-adr.md). Para una decisión nueva: copiar [`plantilla.md`](plantilla.md) con el siguiente número libre, escribirla **antes** de implementar y añadirla a este índice.

| ADR | Título | Estado | Fecha |
|---|---|---|---|
| [ADR-0000](0000-registrar-decisiones-con-adr.md) | Registrar las decisiones de arquitectura con ADR | Aceptado | 2026-12-06 |
| [ADR-0001](0001-portal-como-capa-de-control-delgada.md) | Portal como capa de control delgada | Aceptado | 2026-12-06 |
| [ADR-0002](0002-frontend-solo-habla-con-backend.md) | El frontend solo habla con el backend propio | Aceptado | 2026-12-06 |
| [ADR-0003](0003-integraciones-con-puertos-y-adaptadores.md) | Integraciones detrás de puertos con adaptadores Mock y Real | Aceptado | 2026-12-06 |
| [ADR-0004](0004-unity-catalog-gobierno-adls-almacenamiento.md) | Unity Catalog como gobierno y ADLS Gen2 como almacenamiento | Aceptado | 2026-12-06 |
| [ADR-0005](0005-postgresql-solo-para-datos-del-portal.md) | PostgreSQL propio solo para datos del portal | Aceptado | 2026-12-06 |
| [ADR-0006](0006-plan-b-liviano.md) | Plan B liviano documentado | Aceptado | 2026-12-06 |
| [ADR-0007](0007-roles-por-app-roles-de-entra-id.md) | Roles por App Roles de Entra ID (claim `roles`) | Aceptado | 2026-12-06 |
| [ADR-0008](0008-auth-mode-separado-de-integrations-mode.md) | `AUTH_MODE` separado de `INTEGRATIONS_MODE` | Aceptado | 2026-12-06 |
| [ADR-0009](0009-dbt-sobre-duckdb-en-local.md) | dbt sobre DuckDB en local (target `local`) | Aceptado | 2026-12-06 |
| [ADR-0010](0010-vista-de-demostracion-de-tableros-en-mock.md) | Vista de demostración de tableros en modo mock | Aceptado | 2026-12-06 |
| [ADR-0011](0011-monolito-modular-por-dominio.md) | Monolito modular organizado por dominio | Aceptado | 2026-12-06 |
| [ADR-0012](0012-fastapi-como-backend.md) | FastAPI como framework del backend | Aceptado | 2026-12-06 |
| [ADR-0013](0013-monorepo.md) | Monorepo con frontend, backend, dbt e infraestructura | Aceptado | 2026-12-06 |
| [ADR-0014](0014-frontend-consume-backend-desde-servidor-nextjs.md) | El frontend consume el backend desde el servidor de Next.js (BFF) | Aceptado | 2026-12-06 |
| [ADR-0015](0015-oidc-con-openid-client-y-sesion-cifrada.md) | OIDC con `openid-client` y sesión en cookie cifrada (sin Auth.js) | Aceptado | 2026-12-06 |
| [ADR-0016](0016-persistencia-por-modulo-con-alembic.md) | Persistencia por módulo con SQLAlchemy Core, Alembic y repositorios | Aceptado | 2026-12-06 |
| [ADR-0017](0017-auditoria-fail-closed-e-inmutable.md) | Auditoría *fail-closed* e inmutable en base de datos | Aceptado | 2026-12-06 |
| [ADR-0018](0018-identidad-visual-dark-arkmapix.md) | Identidad visual «Dark» de ARKMAPIX en registro oscuro, con tokens CSS y fuentes autoalojadas | Aceptado | 2026-12-06 |
| [ADR-0019](0019-proyecto-dbt-datos-sinteticos-y-calidad.md) | Proyecto dbt con bronze sintético reproducible, resolución de entidades portable y calidad persistida por dbt | Aceptado | 2026-12-06 |
| [ADR-0020](0020-datos-sensibles-enmascarados-por-defecto.md) | Datos sensibles enmascarados por defecto, revelado explícito y auditado, y catálogo sin valores | Aceptado | 2026-12-06 |
| [ADR-0021](0021-catalogo-mock-desde-dbt-y-duckdb-en-compose.md) | Catálogo mock generado desde dbt y DuckDB servido en compose por un servicio dbt | Aceptado | 2026-12-06 |
| [ADR-0022](0022-exportacion-de-reportes-a-excel.md) | Exportación de reportes a Excel generada por el backend desde gold, auditada y descargada por el BFF | Aceptado | 2026-12-06 |
