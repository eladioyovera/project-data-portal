"""Regla única de datos sensibles (RF-16, ADR-0020)."""

from datetime import date

import pytest

from app.core.auth import Principal, Role
from app.core.privacy import can_view_sensitive, mask_date, mask_name


@pytest.mark.parametrize(
    ("roles", "expected"),
    [
        ({Role.DATA_ENGINEER}, True),
        ({Role.ADMIN, Role.DATA_ENGINEER}, True),
        ({Role.ADMIN}, False),
        ({Role.ANALYST}, False),
        ({Role.VIEWER}, False),
        ({Role.AUDITOR}, False),
        (set(), False),
    ],
)
def test_solo_data_engineer_ve_valores(roles: set[Role], expected: bool):
    assert can_view_sensitive(Principal("x", "X", "x@example.org", frozenset(roles))) is expected


def test_enmascarado():
    assert mask_name("QUISPE MAMANI ROSA") == "Q••• M••• R•••"
    assert mask_name("  ") == "•••"
    assert mask_name(None) is None
    assert mask_date(date(1980, 5, 2)) == "1980"
    assert mask_date(None) is None
