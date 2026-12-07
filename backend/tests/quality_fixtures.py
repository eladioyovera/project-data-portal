"""DuckDB sintético mínimo con las tablas de calidad de dbt (independiente del build de dbt)."""

from dataclasses import replace
from pathlib import Path

import duckdb
import pytest
from fastapi import FastAPI

from app.integrations.warehouse.mock import MockWarehouseClient

SQL = """
create schema silver;
create table silver.quality_test_results as select * from (values
  ('inv-1', timestamp '2026-12-01 08:00', 'unique_dim_persona_persona_sk', 'dim_persona',
   'persona_sk', 'pass', 'error', 0, null, 0.1),
  ('inv-1', timestamp '2026-12-01 08:00', 'dim_persona_pct_sin_documento', 'dim_persona',
   null, 'warn', 'warn', 3, 'Got 3 results', 0.2),
  ('inv-2', timestamp '2026-12-02 08:00', 'unique_dim_persona_persona_sk', 'dim_persona',
   'persona_sk', 'pass', 'error', 0, null, 0.1),
  ('inv-2', timestamp '2026-12-02 08:00', 'not_null_dim_proyecto_monto', 'dim_proyecto',
   'monto', 'fail', 'error', 2, 'Got 2 results', 0.3)
) as t(invocation_id, ejecutado_en, prueba, modelo, columna, estado, severidad, fallas,
       mensaje, duracion_segundos);
create table silver.quality_metrics as select * from (values
  ('sgp_usuarios', 'sgp', 'ing_1', timestamp '2026-11-01', 100, 2, 5, 0, 2.0, 5.0, 0.0, 95.0),
  ('sgp_usuarios', 'sgp', 'ing_2', timestamp '2026-11-08', 110, 1, 4, 1, 0.9, 3.6, 0.9, 96.4)
) as t(tabla, fuente, ingest_id, ingest_ts, filas, duplicados, filas_con_nulos, fuera_de_rango,
       pct_duplicados, pct_nulos, pct_fuera_de_rango, pct_completitud);
create table silver.dim_persona as select * from (values
  ('p1', 'h1', 'QUISPE MAMANI ROSA', date '1980-05-02', 2),
  ('p2', null, 'QUISPE MAMANI ROZA', date '1980-05-02', 1)
) as t(persona_sk, documento_hash, nombre_completo, fecha_nacimiento, fuentes_origen);
create table silver.dim_ubigeo as select '030101' as ubigeo, 'ABANCAY' as distrito;
create table silver.quality_duplicate_candidates as select
  'c1' as candidato_id, 'p1' as persona_sk_a, 'p2' as persona_sk_b, '030101' as ubigeo,
  0.95 as puntaje, 'pendiente' as estado, timestamp '2026-12-01 08:00' as detectado_en;
"""


@pytest.fixture
def quality_db(tmp_path: Path) -> str:
    path = tmp_path / "calidad.duckdb"
    with duckdb.connect(str(path)) as con:
        con.execute(SQL)
    return str(path)


@pytest.fixture
def quality_app(app: FastAPI, quality_db: str) -> FastAPI:
    app.state.integrations = replace(
        app.state.integrations, warehouse=MockWarehouseClient(quality_db)
    )
    return app
