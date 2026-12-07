"""Neutralización de fórmulas en el Excel exportado (ADR-0022)."""

import pytest

from app.modules.reportes.excel import safe_value


@pytest.mark.parametrize("text", ["=1+1", "+1", "-2", "@SUM(A1)", "\tx", "\rx"])
def test_textos_peligrosos_llevan_apostrofo(text: str) -> None:
    assert safe_value(text) == "'" + text


@pytest.mark.parametrize("value", ["Puno", "1 = sí", "", 3, -2.5, None])
def test_valores_normales_no_cambian(value: object) -> None:
    assert safe_value(value) == value
