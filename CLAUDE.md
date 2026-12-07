# CLAUDE.md — Dark, portal maestro de datos (Reto 2: "Datos que deciden")

## Qué es este proyecto
**Dark** es un producto de **ARKMAPIX** (S-20). Su identidad visual sigue el manual de ARKMAPIX en `docs/design/` en registro oscuro (ADR-0018): todos los colores salen de `frontend/src/shared/design/tokens.css` y una prueba rechaza colores fuera de esa paleta.

Portal web que actúa como **capa de control** sobre plataformas de datos ya robustas. NO reemplaza ni reconstruye Azure Data Factory, Databricks, dbt, Unity Catalog ni Power BI: los orquesta, monitorea, gobierna y unifica su acceso.

Contexto: postulación a la convocatoria FONCODES x UTEC Ventures (Reto 2). El portal debe integrarse al SGP y a la app móvil de campo de FONCODES, no reemplazarlos.

## Stack
| Capa | Tecnología |
|---|---|
| Frontend | Next.js (App Router) + React + TypeScript |
| Backend | FastAPI (Python 3.11+, `uv`) — ADR-0012 |
| Autenticación | Microsoft Entra ID (OIDC, SSO, roles por App Roles asignados a grupos) |
| Ingesta | Azure Data Factory |
| Almacenamiento | ADLS Gen2 + Delta Lake |
| Gobierno | Unity Catalog |
| Transformación | dbt-databricks sobre Databricks; dbt-duckdb en local (target `local`) |
| Visualización | Power BI (embebido) + Databricks Dashboards |
| Base propia del portal | PostgreSQL (auditoría, configuración, caché de estados) |

## Documentos (leer en este orden)
1. `docs/01-vision-y-alcance.md`
2. `docs/02-requerimientos-funcionales.md`
3. `docs/03-requerimientos-no-funcionales.md`
4. `docs/04-arquitectura.md`
5. `docs/05-modelo-de-datos.md`
6. `docs/06-api-backend.md`
7. `docs/07-plan-de-implementacion.md`
8. `docs/SUPUESTOS.md` (decisiones y supuestos vigentes)
9. `docs/adr/` (decisiones de arquitectura; índice en `docs/adr/README.md`)

## Hitos
- **H1 — Demo de postulación: 14-dic-2026.** Mocks + datos sintéticos, sin Azure. Alcance exacto por RF en `docs/02-requerimientos-funcionales.md` §9 y calendario en `docs/07-plan-de-implementacion.md`.
- **H2 — Piloto con FONCODES:** desde enero de 2027, integraciones reales.

## Estructura de repositorio esperada
```
/
├── CLAUDE.md
├── docs/
│   └── adr/             # decisiones de arquitectura (ADR-NNNN)
├── frontend/            # Next.js (monolito modular)
│   └── src/
│       ├── app/         # rutas delgadas del App Router
│       ├── modules/     # un módulo por dominio: componentes, api, hooks, navegación
│       └── shared/      # diseño, layout, cliente HTTP, auth
├── backend/             # FastAPI (monolito modular, ADR-0011)
│   ├── app/
│   │   ├── core/        # config, seguridad, errores, logging, registro de módulos, composición
│   │   ├── integrations/# <plataforma>/port.py + mock.py + real.py
│   │   ├── modules/     # auth, pipelines, calidad, catalogo, tableros, reportes, auditoria, admin, ingesta
│   │   │   └── <modulo>/  __init__ (API pública), module, router, service, schemas, repository, tests/
│   │   └── main.py      # compone la app desde el registro de módulos
│   └── tests/           # pruebas de contrato y e2e transversales
├── dbt/                 # proyecto dbt (capas y dominios)
├── infra/               # IaC (Terraform o Bicep)
└── docker-compose.yml   # entorno local con mocks
```

## Reglas de trabajo para Claude Code
- **Implementar por fases** según `docs/07-plan-de-implementacion.md`. No saltar fases. Excepción acordada: en el hito H1 se hacen las fases 0 a 3 completas y solo el subconjunto de las fases 4 a 6 definido en el doc 02 §9.
- **Desarrollo modular (ADR-0011).** Cada funcionalidad vive en su módulo de dominio. Un módulo solo importa `core`, puertos de `integrations` y la API pública (`__init__`) de otros módulos; nunca sus archivos internos. Un módulo nuevo no debe exigir cambios en los existentes. Las fronteras se verifican en CI (`import-linter`, ESLint).
- **ADR obligatorios (ADR-0000).** Toda decisión de arquitectura significativa (estructura, integraciones, seguridad, modelo de datos, despliegue o costosa de revertir) se escribe como ADR en `docs/adr/` con `plantilla.md` **antes** de implementarla, y se añade al índice. Un ADR aceptado no se reescribe: se reemplaza por uno nuevo.
- **Cada requerimiento tiene un ID** (RF-xx, RNF-xx). Referenciarlo en commits y en tests.
- **Desarrollo contra mocks primero.** Las integraciones externas (ADF, Databricks, Unity Catalog, Power BI) se acceden vía interfaces en `integrations/`; cada una debe tener una implementación `Mock` para desarrollo local y tests, y una `Real` configurable por variables de entorno.
- **Nunca** hardcodear secretos, tokens, IDs de tenant ni URLs de workspace. Todo por variables de entorno (ver `.env.example`).
- `AUTH_MODE` (mock|entra) es independiente de `INTEGRATIONS_MODE` (mock|real). `AUTH_MODE=mock` solo con `ENVIRONMENT=local|test`.
- Solo datos sintéticos en el repositorio y en la demo; nunca datos reales de FONCODES.
- **Nunca** exponer datos personales de hogares o usuarios en logs ni en respuestas sin pasar por la capa de autorización y auditoría (RNF-03, RF-16).
- El frontend **solo** habla con el backend propio; nunca llama directo a ADF, Databricks o Power BI.
- El backend **no mueve datos**: dispara pipelines/jobs y lee estados. El procesamiento ocurre en ADF y Databricks.
- Tests obligatorios: unitarios en servicios, de contrato en integraciones (contra mocks), e2e mínimos en flujos críticos (login, ver estado de pipelines, lanzar pipeline).
- Mensajes de commit en español, formato: `feat(RF-04): descripción` (ADR: `docs(ADR-0011): …`).
- **Git:** remoto `origin` = `https://github.com/eladioyovera/project-data-portal.git`. Se trabaja en ramas por fase o funcionalidad (`feat/fase-0-fundaciones`, `feat/RF-04-semaforo`). **Claude nunca hace push ni crea PR**: los hace el responsable del repositorio de forma manual.
- Si un requerimiento es ambiguo, anotar la suposición en `docs/SUPUESTOS.md` y continuar; no bloquearse.

## Comandos
```bash
# Backend
cd backend && uv sync && uv run pytest
uv run uvicorn app.main:app --reload            # requiere .env (copiar de .env.example)
uv run ruff format . && uv run ruff check . && uv run mypy app && uv run lint-imports

# Frontend (Next.js 16: leer node_modules/next/dist/docs/ antes de usar APIs nuevas)
cd frontend && npm install && npm run dev
npm run lint && npm run typecheck && npm test && npm run build
npx playwright install chromium && npm run e2e      # e2e contra el stack de docker compose

# dbt (local, DuckDB con datos sintéticos; ADR-0019)
cd dbt && uv sync && export DBT_PROFILES_DIR=. && uv run dbt deps && uv run dbt build --target local
uv run python scripts/generar_sinteticos.py         # regenerar seeds (no editar los CSV a mano)
uv run dbt docs generate --target local && uv run python scripts/exportar_catalogo.py  # catálogo mock del backend (ADR-0021)
# dbt (Databricks, requiere credenciales y DBT_HASH_SALT)
cd dbt && uv run dbt build --target dev

# Entorno local completo (frontend :3000, backend :8000, PostgreSQL :5442)
cp .env.example .env && docker compose up --build
```

## Definición de terminado (por funcionalidad)
- [ ] Cumple los criterios de aceptación del RF correspondiente
- [ ] Tests pasan (unit + contrato)
- [ ] Control de acceso por rol verificado
- [ ] Evento de auditoría registrado si toca datos sensibles
- [ ] Documentación de endpoint actualizada en `docs/06-api-backend.md`
