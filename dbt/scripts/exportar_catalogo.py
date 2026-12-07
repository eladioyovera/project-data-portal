"""Exporta el catálogo mock del backend desde los artefactos de dbt (ADR-0021).

Lee `target/manifest.json` y `target/catalog.json` (ejecutar antes `dbt docs generate`) y escribe
`backend/app/integrations/catalog/mock_catalog.json` con las tablas físicas de bronze, silver y
gold, sus columnas (tipo al estilo de Unity Catalog, descripción, etiqueta `sensible`) y el linaje
entre tablas físicas. Los modelos efímeros se colapsan: el linaje salta a través de ellos.

Uso:
    uv run python scripts/exportar_catalogo.py           # escribe el JSON
    uv run python scripts/exportar_catalogo.py --check   # falla si difiere (CI)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

DBT_DIR = Path(__file__).resolve().parents[1]
TARGET = DBT_DIR / "target"
SALIDA = DBT_DIR.parent / "backend" / "app" / "integrations" / "catalog" / "mock_catalog.json"
CATALOGO = "{catalogo}"  # el Mock lo reemplaza por UC_CATALOG
ESQUEMAS = ("bronze", "silver", "gold")

# Tipos de DuckDB → nombres de Unity Catalog.
TIPOS = {
    "VARCHAR": "string",
    "DOUBLE": "double",
    "FLOAT": "float",
    "INTEGER": "int",
    "BIGINT": "bigint",
    "HUGEINT": "decimal(38,0)",
    "DATE": "date",
    "TIMESTAMP": "timestamp",
    "BOOLEAN": "boolean",
}


def tipo_uc(tipo: str) -> str:
    base = tipo.upper()
    if base.startswith("DECIMAL"):
        return base.lower()
    return TIPOS.get(base, base.lower())


def meta(node: dict) -> dict:
    return {**node.get("meta", {}), **node.get("config", {}).get("meta", {})}


def construir(manifest: dict, catalog: dict) -> dict:
    nodos = {**manifest["nodes"], **manifest["sources"]}
    fuentes = {(s["schema"], s["name"]): s for s in manifest["sources"].values()}
    tipos_por_relacion = {
        (n["metadata"]["schema"], n["metadata"]["name"]): n["columns"]
        for n in [*catalog["nodes"].values(), *catalog["sources"].values()]
    }

    def es_fisico(n: dict) -> bool:
        if n["resource_type"] == "source":
            return n["schema"] in ESQUEMAS
        if n["resource_type"] not in ("model", "seed"):
            return False
        return n["config"].get("materialized") != "ephemeral" and n["schema"] in ESQUEMAS

    def nombre(n: dict) -> str:
        return f"{CATALOGO}.{n['schema']}.{n.get('alias') or n['name']}"

    tablas: dict[str, dict] = {}
    for _uid, n in sorted(nodos.items()):
        if not es_fisico(n):
            continue
        clave = (n["schema"], n.get("alias") or n["name"])
        # En local, bronze son seeds; la descripción y etiquetas viven en la fuente equivalente.
        doc = fuentes.get(clave, n) if n["resource_type"] == "seed" else n
        columnas_doc = doc.get("columns", {})
        tipos = tipos_por_relacion.get(clave, {})
        columnas = []
        for col in sorted(tipos.values(), key=lambda c: c["index"]):
            d = columnas_doc.get(col["name"], {})
            columnas.append({
                "name": col["name"],
                "data_type": tipo_uc(col["type"]),
                "description": d.get("description", ""),
                "sensitive": bool(meta(d).get("sensible", False)),
            })  # fmt: skip
        full = nombre(n)
        if full in tablas:  # seed y fuente de la misma tabla bronze
            continue
        tablas[full] = {
            "full_name": full,
            "name": clave[1],
            "description": (doc.get("description") or "").strip(),
            "owner": meta(doc).get("propietario") or meta(n).get("propietario", ""),
            "columns": columnas,
        }

    def padres_fisicos(uid: str, vistos: set[str]) -> set[str]:
        resultado: set[str] = set()
        for padre in nodos.get(uid, {}).get("depends_on", {}).get("nodes", []):
            if padre in vistos or padre not in nodos:
                continue
            vistos.add(padre)
            if es_fisico(nodos[padre]):
                resultado.add(nombre(nodos[padre]))
            else:
                resultado |= padres_fisicos(padre, vistos)
        return resultado

    aristas = sorted({
        (padre, nombre(n))
        for uid, n in nodos.items()
        if es_fisico(n) and n["resource_type"] == "model"
        for padre in padres_fisicos(uid, set())
    })  # fmt: skip
    return {
        "generado_desde": "dbt manifest.json + catalog.json (ADR-0021)",
        "tables": sorted(tablas.values(), key=lambda t: t["full_name"]),
        "edges": [{"source": s, "target": t} for s, t in aristas],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="verificar sin escribir")
    args = parser.parse_args()
    try:
        manifest = json.loads((TARGET / "manifest.json").read_text(encoding="utf-8"))
        catalog = json.loads((TARGET / "catalog.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        print("Faltan artefactos: ejecute `dbt docs generate --target local`.", file=sys.stderr)
        return 2
    contenido = json.dumps(construir(manifest, catalog), ensure_ascii=False, indent=1) + "\n"
    if args.check:
        if not SALIDA.exists() or SALIDA.read_text(encoding="utf-8") != contenido:
            print(
                f"{SALIDA.name} desactualizado: ejecute scripts/exportar_catalogo.py",
                file=sys.stderr,
            )
            return 1
        print(f"{SALIDA.name} al día.")
        return 0
    SALIDA.write_text(contenido, encoding="utf-8")
    data = json.loads(contenido)
    print(f"{len(data['tables'])} tablas y {len(data['edges'])} aristas → {SALIDA}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
