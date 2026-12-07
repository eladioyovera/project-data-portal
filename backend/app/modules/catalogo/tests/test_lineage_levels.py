"""Niveles del grafo de linaje (RF-14): cada arista avanza al menos una columna."""

from app.integrations.catalog.port import LineageEdge, LineageGraph
from app.modules.catalogo.service import _levels


def test_camino_mas_largo_define_el_nivel():
    # a → b → t y a → t: `a` debe quedar a la izquierda de `b`, no al lado.
    graph = LineageGraph(
        table="t",
        upstream=["b", "a"],
        downstream=["d"],
        edges=[
            LineageEdge(source="b", target="t"),
            LineageEdge(source="a", target="t"),
            LineageEdge(source="a", target="b"),
            LineageEdge(source="t", target="d"),
        ],
    )
    assert _levels(graph) == {"t": 0, "b": -1, "a": -2, "d": 1}
