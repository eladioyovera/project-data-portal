"""ADR-0011: descubrimiento y selección de módulos."""

import pytest

from app.core.modules import discover_modules, select_modules
from app.main import MODULES_PACKAGE


def test_descubre_el_modulo_de_referencia():
    names = [d.name for d in discover_modules(MODULES_PACKAGE)]
    assert "salud" in names


def test_select_modules_filtra_por_enabled_modules():
    defs = discover_modules(MODULES_PACKAGE)
    assert [d.name for d in select_modules(defs, frozenset({"salud"}))] == ["salud"]
    assert select_modules(defs, None) == defs


def test_select_modules_rechaza_modulos_inexistentes():
    with pytest.raises(ValueError, match="inexistentes: fantasma"):
        select_modules(discover_modules(MODULES_PACKAGE), frozenset({"fantasma"}))
