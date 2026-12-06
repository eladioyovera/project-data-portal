"""Casos de uso del módulo `salud`."""

import asyncio
from collections.abc import Awaitable, Callable, Mapping

from app.modules.salud.schemas import CheckStatus, OverallStatus

Check = Callable[[], Awaitable[bool]]


async def run_checks(
    checks: Mapping[str, Check], timeout_seconds: float = 3.0
) -> dict[str, CheckStatus]:
    """Ejecuta los chequeos en paralelo; un chequeo lento o con excepción cuenta como error."""

    async def _one(check: Check) -> CheckStatus:
        try:
            ok = await asyncio.wait_for(check(), timeout=timeout_seconds)
        except Exception:
            return CheckStatus.ERROR
        return CheckStatus.OK if ok else CheckStatus.ERROR

    names = list(checks)
    results = await asyncio.gather(*(_one(checks[n]) for n in names))
    return dict(zip(names, results, strict=True))


def overall(results: Mapping[str, CheckStatus]) -> OverallStatus:
    """RNF-16: el portal sigue respondiendo aunque una dependencia falle (estado degradado)."""
    if all(r is CheckStatus.OK for r in results.values()):
        return OverallStatus.OK
    return OverallStatus.DEGRADED
