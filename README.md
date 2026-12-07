# Dark — Portal maestro de datos para FONCODES (Reto 2: "Datos que deciden")

**Dark** es un producto de **ARKMAPIX**. Capa de control sobre las plataformas de datos de FONCODES: orquesta y monitorea la ingesta
(Azure Data Factory, Databricks), muestra la calidad, el catálogo y el linaje (dbt, Unity
Catalog), unifica el acceso a los tableros (Power BI) y audita el acceso a datos personales
(Ley N° 29733). No reemplaza al SGP ni a la app de campo: se integra con ellos.

Identidad visual: manual de ARKMAPIX en [`docs/design/`](docs/design/), aplicado en registro
oscuro con tokens CSS en `frontend/src/shared/design/tokens.css` (ADR-0018).

## Arranque rápido (todo con mocks y datos sintéticos)

```bash
cp .env.example .env
docker compose up --build
```

| Servicio | URL |
|---|---|
| Portal (frontend) | http://localhost:3000 |
| API (Swagger) | http://localhost:8000/docs |
| Estado de la plataforma | http://localhost:8000/api/v1/health |

En local, el login es simulado (`AUTH_MODE=mock`): `/login` muestra un usuario de prueba por rol
(administrador, ingeniero de datos, analista, directivo, auditor y uno sin rol).

## Estructura

| Carpeta | Contenido |
|---|---|
| `backend/` | FastAPI, monolito modular: `app/core`, `app/integrations` (puertos + Mock/Real), `app/modules` |
| `frontend/` | Next.js 16: `src/app` (rutas), `src/modules` (un módulo por dominio), `src/shared` |
| `dbt/` | Proyecto dbt bronze → silver → gold (fase 3) |
| `infra/` | Infraestructura como código (fase 7) |
| `docs/` | Requerimientos, arquitectura, plan, supuestos y [ADR](docs/adr/README.md) |

## Desarrollo

```bash
# Backend
cd backend && uv sync
uv run pytest                                    # unitarias, contrato y fronteras
uv run ruff check . && uv run mypy app && uv run lint-imports

# Frontend
cd frontend && npm install
npm run dev
npm run lint && npm run typecheck && npm test
npm run e2e                                      # con el stack levantado (docker compose up)
```

Reglas de trabajo, convenciones y definición de terminado: [`CLAUDE.md`](CLAUDE.md).
Plan por fases e hitos: [`docs/07-plan-de-implementacion.md`](docs/07-plan-de-implementacion.md).
