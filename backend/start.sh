#!/bin/sh
# Arranque del backend: aplica migraciones (ADR-0016) y levanta la API.
set -e
alembic upgrade head
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --no-access-log
