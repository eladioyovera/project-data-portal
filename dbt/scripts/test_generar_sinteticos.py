"""Pruebas del generador de bronze sintético (ADR-0019, S-11)."""

import csv
import io
import re

import pytest
from generar_sinteticos import LOTES, Gen


@pytest.fixture(scope="module")
def archivos() -> dict[str, list[dict[str, str]]]:
    return {
        nombre: list(csv.DictReader(io.StringIO(contenido)))
        for nombre, contenido in Gen().run().items()
    }


def test_es_determinista():
    assert Gen().run() == Gen().run()


def test_bronze_tiene_columnas_tecnicas(archivos):
    for nombre, filas in archivos.items():
        if nombre.startswith("bronze/"):
            assert {"_ingest_id", "_ingest_ts", "_source_system", "_source_file", "_row_hash"} <= (
                filas[0].keys()
            ), nombre


def test_datos_llegan_en_todos_los_lotes(archivos):
    lotes = {f["_ingest_id"][-8:] for f in archivos["bronze/sgp_usuarios.csv"]}
    assert lotes == {f"{d:%Y%m%d}" for d in LOTES}


def test_se_inyectan_los_problemas_del_pliego(archivos):
    usuarios = archivos["bronze/sgp_usuarios.csv"]
    documentos = [u["numero_documento"] for u in usuarios]
    assert any("-" in d or d != d.strip() for d in documentos), "documentos con formato"
    assert any(re.fullmatch(r"\d{2}/\d{2}/\d{4}", u["fecha_nacimiento"]) for u in usuarios)
    assert any(u["nombres"].isupper() for u in usuarios), "mayúsculas mezcladas"
    assert len(usuarios) > len({re.sub(r"\D", "", d).zfill(8) for d in documentos})
    padron = archivos["bronze/excel_padron_participantes.csv"]
    assert any(p["dni"] == "" for p in padron), "personas sin documento"
    valores = [f["valor"] for f in archivos["bronze/excel_linea_base.csv"]]
    assert any(v.startswith("-") for v in valores) and any("," in v for v in valores)


def test_variables_de_cada_portafolio_estan_armonizadas(archivos):
    mapa = {
        (r["portafolio"], r["variable_origen"])
        for r in archivos["referencia/ref_variable_armonizada.csv"]
    }
    for tabla in ("bronze/excel_linea_base.csv", "bronze/excel_linea_salida.csv"):
        assert {(f["portafolio"], f["variable"]) for f in archivos[tabla]} <= mapa
