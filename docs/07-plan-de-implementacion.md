# 07 — Plan de implementación

Plan por fases para ejecutar con Claude Code. Cada fase termina con un entregable verificable. No avanzar a la siguiente sin cumplir la definición de terminado de la actual.

## Resumen
| Fase | Nombre | Resultado | Requerimientos |
|---|---|---|---|
| 0 | Fundaciones | Repositorio, CI, entorno local con mocks, esqueleto modular | RNF-19 a RNF-23, RNF-30, RNF-33 |
| 1 | Autenticación y esqueleto | Login con Entra ID y roles | RF-01 a RF-03, RNF-01, RNF-02 |
| 2 | Pipelines | Semáforo, historial y ejecución | RF-04 a RF-07, RF-22 |
| 3 | Modelo de datos con dbt | Bronze, silver, gold y tests | doc 05, RF-09, RF-10 |
| 4 | Calidad y catálogo | Vistas de calidad, catálogo y linaje | RF-09 a RF-16 |
| 5 | Tableros y reportes | Embebido y exportación | RF-17 a RF-21 |
| 6 | Auditoría y endurecimiento | Auditoría completa, seguridad, observabilidad | RF-22 a RF-25, RNF-03 a RNF-10, RNF-24 a RNF-26 |
| 7 | Piloto | Integración real y validación con FONCODES | Todos |

## Hito H1 — Demo de postulación (6 al 14 de diciembre de 2026)
La convocatoria cierra el 14-dic-2026 y exige un producto funcional. H1 ejecuta **las fases 0 a 3 completas** y **un subconjunto acotado de las fases 4 a 6** (ver doc 02, sección 9), todo contra mocks y datos sintéticos. Lo pendiente de las fases 4 a 6 se completa después de H1, en orden, antes del piloto (fase 7).

| Fecha | Trabajo | Entregable verificable |
|---|---|---|
| 6–7 dic | Fase 0 y fase 1 (login simulado + Entra ID configurable) | `docker compose up` levanta todo; cada rol ve solo sus módulos |
| 8–9 dic | Fase 2: pipelines contra Mock | Se lanza un pipeline y se ve su estado final; auditoría `pipeline.run` |
| 10–11 dic | Fase 3: dbt sobre DuckDB con datos sintéticos; calidad (RF-09 a RF-11) y catálogo/linaje (RF-13, RF-14, RF-16) desde Mock | `dbt build --target local` en verde; pantallas de calidad y catálogo |
| 12 dic | Tableros de demostración (RF-17 a RF-19), indicadores (RF-20), exportación Excel (RF-21), consulta de auditoría (RF-23) | Un directivo abre ambos tableros y un analista exporta |
| 13 dic | Pulido, README, guion y grabación de la demo, revisión de los criterios de evaluación | Demo reproducible desde cero |
| 14 dic | Postulación (formulario antes de las 23:59) | Postulación enviada |

**Corte de alcance si hay retraso** (en este orden): RF-15 → RF-11 → exportación Excel → vista de RF-19. Nunca se recortan el login por roles, los pipelines ni la auditoría.

## Fase 0 — Fundaciones
**Tareas**
1. Inicializar el repositorio git (remoto `origin` en GitHub; push y PR manuales) y crear la estructura definida en `CLAUDE.md`.
2. Configurar el backend FastAPI como monolito modular (ADR-0011): `core/` (configuración, errores, logging, registro de módulos, composición), `integrations/` y `modules/`, con `/health` y la generación de OpenAPI.
3. Configurar el frontend Next.js con TypeScript, linter y formateador, con `src/modules/`, `src/shared/` y registro de navegación por módulo.
4. Crear `docker-compose.yml` con frontend, backend y PostgreSQL.
5. Definir las interfaces de `integrations/` y sus implementaciones `Mock`.
6. Configurar CI (GitHub Actions): lint, tipos, tests, reglas de dependencia entre módulos (`import-linter` y ESLint) y escaneo de secretos.
7. Crear `.env.example` (con `ENVIRONMENT`, `AUTH_MODE`, `INTEGRATIONS_MODE`, `LOCAL_DUCKDB_PATH`) y mantener `docs/SUPUESTOS.md`.

8. Crear un módulo de ejemplo mínimo en backend y frontend que sirva de plantilla para los demás.

**Terminado cuando:** `docker compose up` levanta todo, el CI pasa en verde y una violación de frontera entre módulos hace fallar la CI.

## Fase 1 — Autenticación y esqueleto
**Tareas**
1. Integrar Entra ID en el frontend (Auth.js con proveedor Microsoft, o MSAL).
2. Validar tokens en el backend (JWKS, audiencia, emisor, expiración).
3. Mapear los App Roles de Entra ID (claim `roles`) a roles del portal y crear el decorador `require_role`.
4. Implementar `GET /me` y el layout del portal con navegación según rol.
5. Para desarrollo local, un modo de autenticación simulada activable con `AUTH_MODE=mock`, permitido solo si `ENVIRONMENT=local|test` (el backend no arranca en otro caso).

**Terminado cuando:** un usuario por cada rol ve únicamente sus módulos y los tests de acceso denegado pasan.

**Implementado** (rama `feat/fase-1-autenticacion`): OIDC con `openid-client` y sesión cifrada (ADR-0015); verificación de tokens en el backend; `require_role` y módulos protegidos por defecto; `GET /me`; menú por rol con esqueletos de los módulos de las fases 2 a 6; pruebas e2e con Playwright en CI (login por rol, acceso denegado, cierre de sesión, cookie alterada). El evento de auditoría `auth.login` se registra en la fase 2, cuando exista el módulo `auditoria` (S-15).

## Fase 2 — Pipelines
**Tareas**
1. Implementar `PipelineClient` real (ADF y Databricks Jobs) y su Mock.
2. Endpoints de `/pipelines` (lista, detalle, historial, ejecución).
3. Tarea periódica que actualiza `pipeline_status_cache`.
4. Pantalla de pipelines con semáforo por fuente, historial y botón de ejecución.
5. Registrar `pipeline.run` en auditoría.

**Terminado cuando:** se lanza un pipeline desde el portal contra el Mock y se ve su estado final; los tests de contrato pasan.

**Implementado** (rama `feat/fase-2-pipelines`): módulos `pipelines` y `auditoria`; persistencia con SQLAlchemy Core y Alembic (ADR-0016), con migraciones al arrancar el contenedor; caché del semáforo con tarea periódica y degradación controlada; auditoría fail-closed e inmutable (ADR-0017), incluido `auth.login` vía `POST /auth/session`; pantallas de semáforo, detalle con historial y ejecución con seguimiento; e2e de lanzar pipeline; pruebas contra PostgreSQL real en CI. Los clientes reales de ADF y Databricks Jobs (tarea 1) quedan para H2: en H1 solo existe el Mock (doc 02 §9).

## Fase 3 — Modelo de datos con dbt
**Tareas**
1. Crear el proyecto dbt con `sources` para bronze y dos targets: `local` (dbt-duckdb) y `dev` (dbt-databricks).
2. Modelos silver: dimensiones y hechos de `docs/05-modelo-de-datos.md`.
3. Reglas de estandarización, deduplicación y tabla puente de entidades.
4. Pruebas de dbt obligatorias y guardado de resultados en `quality_test_results`.
5. Modelos gold: `mart_emprendimientos_clasificacion`, `mart_resultados_portafolio`, `ind_operativos`, `ind_resultado`.
6. Datos sintéticos de ejemplo (sin datos reales) para desarrollar y demostrar.

**Terminado cuando:** `dbt build --target local` corre completo con datos sintéticos y los tests pasan; el proyecto compila también para el target `dev` (Databricks).

**Implementado** (rama `feat/fase-3-dbt`, ADR-0019): proyecto `dbt/` con `uv`; generador determinista de bronze sintético (10 tablas, ≈ 7 900 filas, 6 lotes de ingesta); staging efímero; 8 dimensiones, 4 hechos, `bridge_entidad_fuente` con resolución por documento, coincidencia exacta o sin resolver; `quality_metrics`, `quality_duplicate_candidates` y `quality_test_results` (hook); 4 modelos gold y definiciones de indicadores; 103 pruebas de datos (4 advertencias de calidad esperadas) y 2 unit tests; compilación para Databricks sin conexión; job `dbt` en CI.

## Fase 4 — Calidad y catálogo
**Tareas**
1. `quality`: endpoints y pantallas de tests, métricas y duplicados.
2. `catalog`: `UnityCatalogClient` (real y Mock), árbol, metadatos, linaje y búsqueda.
3. Etiquetado de columnas sensibles y enmascaramiento por rol.

**Terminado cuando:** un analista navega el catálogo, ve el linaje de un indicador y no puede ver columnas sensibles.

**Estado H1 (6-dic-2026):** hecho el subconjunto H1 (RF-09, RF-10, RF-11, RF-13, RF-14, RF-15 y RF-16) contra Mock, con el catálogo generado desde dbt y el DuckDB servido por el servicio `dbt` de compose (ADR-0020, ADR-0021). La e2e `catalogo.spec.ts` verifica el criterio de terminado. Pendiente para después de H1: RF-12 (confirmar o descartar duplicados) y el `UnityCatalogClient` real.

## Fase 5 — Tableros y reportes
**Tareas**
1. `PowerBIClient`: tokens de embebido con alcance mínimo.
2. `dashboard_registry` y endpoints de tableros.
3. Pantalla de tableros con embebido y renovación de token.
4. Construir los dos tableros base: clasificación de emprendimientos y resultados por portafolio.
5. Exportación a Excel y PDF respetando filtros y permisos.

**Terminado cuando:** un directivo abre ambos tableros desde el portal y un analista exporta un reporte. En H1 vale con la vista de demostración y Excel; el embebido de Power BI y el PDF se cierran antes del piloto.

**Estado H1 (6-dic-2026):** hecho el subconjunto H1: listado de tableros por rol y vista de demostración de ambos tableros desde gold (RF-17 a RF-19), indicadores con definición (RF-20) y exportación a Excel auditada (RF-21, ADR-0022). También la consulta de auditoría de la fase 6 (RF-23). La e2e `tableros.spec.ts` verifica el criterio de terminado. Pendiente para después de H1: `PowerBIClient` real con renovación de token, PDF y el tablero en Power BI.

## Fase 6 — Auditoría y endurecimiento
**Tareas**
1. Auditoría completa de los eventos de la tabla del doc 06 y pantalla de consulta.
2. Administración de conexiones con referencia a Key Vault.
3. Carga manual de Excel con validación.
4. Logs estructurados, identificador de correlación, `/health` ampliado y métricas.
5. Revisión de seguridad (OWASP, cabeceras, rate limiting) y de que no haya datos personales en logs.
6. Documentar el plan B liviano y la estimación de costos.

**Terminado cuando:** se cumple el checklist de seguridad y cumplimiento (RNF-01 a RNF-10) y la cobertura supera el 70%.

## Fase 7 — Piloto
**Tareas**
1. Confirmar con FONCODES: acceso al SGP (API o base de datos), nube autorizada, portafolio piloto y data steward.
2. Cambiar `INTEGRATIONS_MODE=real` en el entorno de piloto.
3. Cargar datos reales del portafolio piloto con las 2 o 3 fuentes acordadas.
4. Validar indicadores con el equipo de FONCODES y ajustar definiciones.
5. Capacitar a los roles y recoger retroalimentación.

**Terminado cuando:** FONCODES valida al menos los tableros de clasificación y de resultados por portafolio con datos reales.

## Preguntas abiertas para FONCODES
1. ¿El SGP ofrece API, o solo acceso a base de datos o exportaciones?
2. ¿Qué nube y región están autorizadas? ¿Ya usan Azure o Microsoft 365?
3. ¿Qué portafolio se usa para el piloto y qué instrumentos de línea base y salida tiene?
4. ¿Quién será el responsable de la calidad del dato (data steward)?
5. ¿Qué indicadores operativos y de resultado son prioritarios y con qué definición?
6. ¿Existe una política interna de retención de auditoría?

## Orden sugerido para empezar con Claude Code
```text
1. "Lee CLAUDE.md y los documentos en docs/. Ejecuta la Fase 0 del plan."
2. "Continúa con la Fase 1. Usa AUTH_MODE=mock para probar."
3. Repetir por fase según el calendario del hito H1, revisando el criterio de terminado antes de avanzar.
```
