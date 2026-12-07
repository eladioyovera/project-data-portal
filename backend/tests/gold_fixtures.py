"""DuckDB sintético mínimo con la capa gold (independiente del build de dbt)."""

from dataclasses import replace
from pathlib import Path

import duckdb
import pytest
from fastapi import FastAPI

from app.integrations.warehouse.mock import MockWarehouseClient

SQL = """
create schema gold;
create table gold.mart_emprendimientos_clasificacion as select * from (values
  (202411, 2024, 'CUSCO', 'Agropecuaria', 'Individual', 'Inicial', 3),
  (202412, 2024, 'CUSCO', 'Agropecuaria', 'Individual', 'Inicial', 2),
  (202412, 2024, 'CUSCO', 'Agropecuaria', 'Individual', 'Consolidado', 1),
  (202412, 2024, 'PUNO', 'Servicios', 'Asociativo', 'En desarrollo', 4),
  (202412, 2023, 'PUNO', 'Servicios', 'Asociativo', 'Inicial', 5)
) as t(anio_mes, portafolio, departamento, linea, tipo, nivel_avance, emprendimientos);
create table gold.mart_resultados_portafolio as select * from (values
  (2024, 'ventas_mensuales', 'Ventas mensuales', 'S/', 98, 996.46, 1344.47, 348.01, 34.92),
  (2023, 'ventas_mensuales', '=HYPERLINK("http://x")', 'S/', 90, 900.0, 1000.0, 100.0, 11.11)
) as t(portafolio, variable_codigo, variable_nombre, unidad, emprendimientos, promedio_base,
       promedio_salida, cambio_absoluto, cambio_porcentual);
create table gold.ref_indicador_definicion as select * from (values
  ('IO-01', 'Avance financiero', 'operativo', 'Desembolsado / aprobado', 'fact_desembolso',
   'Mensual', 'Unidad de proyectos', '%'),
  ('IR-01', 'Variación de ventas', 'resultado', '(salida - base) / base', 'fact_linea_salida',
   'Por portafolio', 'Unidad de monitoreo', '%'),
  ('IR-09', 'Sin valores aún', 'resultado', 'x', 'y', 'Anual', 'z', '%')
) as t(codigo, nombre, tipo, formula, fuente, periodicidad, responsable, unidad);
create table gold.ind_operativos as select * from (values
  ('IO-01', 'Avance financiero', 2024, 91.7, '%', 917.0, 1000.0, date '2026-12-01')
) as t(indicador_codigo, indicador_nombre, portafolio, valor, unidad, numerador, denominador,
       fecha_corte);
create table gold.ind_resultado as select * from (values
  ('IR-01', 'Variación de ventas', 2024, 23.25, '%', 35, date '2026-12-01'),
  ('IR-01', 'Variación de ventas', 2023, 10.0, '%', 30, date '2026-12-01')
) as t(indicador_codigo, indicador_nombre, portafolio, valor, unidad, emprendimientos,
       fecha_corte);
"""


@pytest.fixture
def gold_db(tmp_path: Path) -> str:
    path = tmp_path / "almacen.duckdb"  # no "gold": DuckDB nombra el catálogo como el archivo
    with duckdb.connect(str(path)) as con:
        con.execute(SQL)
    return str(path)


@pytest.fixture
def gold_app(app: FastAPI, gold_db: str) -> FastAPI:
    app.state.integrations = replace(app.state.integrations, warehouse=MockWarehouseClient(gold_db))
    return app
