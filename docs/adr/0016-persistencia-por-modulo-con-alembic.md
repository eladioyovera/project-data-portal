# ADR-0016: Persistencia por módulo con SQLAlchemy Core, Alembic y repositorios

- **Estado:** Aceptado
- **Fecha:** 2026-12-06
- **Requerimientos relacionados:** RF-04, RF-22, RF-23, RNF-12, RNF-13, RNF-16, RNF-20, RNF-23, ADR-0005, ADR-0011

## Contexto
Desde la fase 2 el portal persiste datos propios en PostgreSQL: eventos de auditoría y caché de estado de pipelines (doc 05 §6). La arquitectura modular (ADR-0011) exige que cada módulo sea dueño de sus datos y que agregar un módulo no obligue a tocar otros. Las pruebas unitarias deben correr sin base de datos, y la persistencia real debe probarse contra PostgreSQL (no contra un sustituto como SQLite, que no tiene `JSONB`, `TIMESTAMPTZ` ni triggers).

## Decisión
- **Propiedad:** cada módulo define sus tablas en `app/modules/<modulo>/tables.py` con SQLAlchemy Core sobre un `MetaData` compartido (`app/core/db.py`). Ningún módulo lee ni escribe tablas de otro: usa su API pública.
- **Migraciones:** un único historial de Alembic en `backend/migrations/`. Cada revisión indica en su mensaje el módulo afectado. El contenedor del backend ejecuta `alembic upgrade head` antes de arrancar.
- **Repositorios:** cada módulo accede a sus tablas mediante un repositorio con dos implementaciones: `Sql…Repository` (PostgreSQL) e `InMemory…Repository` (pruebas). El repositorio se inyecta como dependencia de FastAPI, de modo que las pruebas de API lo reemplazan sin base de datos.
- **Pruebas de persistencia:** las pruebas marcadas `db` corren contra PostgreSQL real (`TEST_DATABASE_URL`). En CI hay un servicio PostgreSQL y son obligatorias (`REQUIRE_DB_TESTS=1`); en local se omiten si no hay base disponible.
- **Tareas periódicas:** un módulo puede declarar tareas periódicas en su `ModuleDefinition`; la aplicación las arranca y detiene con su ciclo de vida.

## Consecuencias
- (+) Cada módulo es dueño de su esquema; las fronteras de ADR-0011 también rigen los datos.
- (+) Pruebas rápidas sin base y pruebas fieles contra PostgreSQL real.
- (−) Dos implementaciones por repositorio. Se mitiga con un contrato de pruebas común.
- (−) Con varias réplicas, las tareas periódicas se ejecutan en cada una. Es aceptable en el MVP porque las operaciones son idempotentes (upsert); si fuera necesario, se usará un bloqueo consultivo de PostgreSQL.

## Alternativas consideradas
- ORM declarativo con modelos compartidos: acopla módulos a través de relaciones entre clases.
- Un historial de Alembic por módulo (`version_locations`): más aislamiento, pero más complejidad para un solo despliegue.
- SQLite en pruebas: no reproduce `JSONB`, `TIMESTAMPTZ` ni triggers.
