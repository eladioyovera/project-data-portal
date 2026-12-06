"""Pruebas unitarias del módulo salud (RNF-26, RNF-16)."""

import asyncio

from app.modules.salud.schemas import CheckStatus, OverallStatus
from app.modules.salud.service import overall, run_checks


async def _ok() -> bool:
    return True


async def _false() -> bool:
    return False


async def _boom() -> bool:
    raise RuntimeError("caído")


async def _slow() -> bool:
    await asyncio.sleep(1)
    return True


async def test_run_checks_clasifica_cada_dependencia():
    results = await run_checks(
        {"a": _ok, "b": _false, "c": _boom, "d": _slow}, timeout_seconds=0.05
    )
    assert results == {
        "a": CheckStatus.OK,
        "b": CheckStatus.ERROR,
        "c": CheckStatus.ERROR,
        "d": CheckStatus.ERROR,
    }


def test_overall_degradado_si_alguna_dependencia_falla():
    assert overall({"a": CheckStatus.OK}) is OverallStatus.OK
    assert overall({"a": CheckStatus.OK, "b": CheckStatus.ERROR}) is OverallStatus.DEGRADED
