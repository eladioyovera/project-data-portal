# ADR-0012: FastAPI como framework del backend

- **Estado:** Aceptado
- **Fecha:** 2026-12-06
- **Requerimientos relacionados:** RNF-21, RNF-22

## Contexto
`CLAUDE.md` admitía FastAPI o NestJS. El ecosistema de datos (dbt, Databricks SDK, Azure SDK, DuckDB) es nativo de Python.

## Decisión
El backend se implementa con FastAPI (Python 3.11+), gestionado con `uv`, con Pydantic v2, SQLAlchemy 2 asíncrono y Alembic para migraciones de la base del portal, y `ruff` y `mypy` como linter, formateador y verificador de tipos.

## Consecuencias
- (+) SDKs oficiales de Azure y Databricks en Python; OpenAPI automática (RNF-22).
- (+) Un solo lenguaje para backend, dbt y scripts de datos sintéticos.
- (−) Dos lenguajes en el monorepo (Python y TypeScript).

## Alternativas consideradas
- NestJS: buena estructura modular, pero SDKs de datos menos maduros en Node.
