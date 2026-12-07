"""Tableros, vista de demostración e indicadores (RF-17 a RF-20; ADR-0010, S-31 a S-33)."""

from collections import defaultdict
from typing import Any

from app.core.auth import Principal
from app.core.config import IntegrationsMode, Settings
from app.core.errors import NotFoundError
from app.integrations.dashboards.port import DashboardClient
from app.modules.tableros.repository import DashboardRepository, GoldRepository
from app.modules.tableros.schemas import (
    ClassificationDemo,
    Count,
    CrossCount,
    Dashboard,
    DashboardRecord,
    Embed,
    FilterOptions,
    GoldFilters,
    Indicator,
    IndicatorValue,
    MonthCount,
    ResultsDemo,
    VariableResult,
)

NIVELES = ["Inicial", "En desarrollo", "Consolidado"]  # orden del avance, no alfabético


def _counts(totals: dict[str, int], order: list[str] | None = None) -> list[Count]:
    keys = order if order else sorted(totals, key=lambda k: (-totals[k], k))
    return [Count(label=k, value=totals[k]) for k in keys if k in totals]


class DashboardService:
    def __init__(
        self,
        registry: DashboardRepository,
        gold: GoldRepository,
        client: DashboardClient,
        settings: Settings,
    ) -> None:
        self._registry = registry
        self._gold = gold
        self._client = client
        self._settings = settings

    async def _allowed(self, principal: Principal) -> list[DashboardRecord]:
        roles = {r.value for r in principal.roles}
        return [d for d in await self._registry.list_all() if roles & set(d.allowed_roles)]

    async def _get(self, principal: Principal, dashboard_id: str) -> DashboardRecord:
        """404 también si existe pero el rol no lo tiene: no revela qué tableros hay."""
        for d in await self._allowed(principal):
            if d.id == dashboard_id:
                return d
        raise NotFoundError(f"El tablero '{dashboard_id}' no existe")

    async def list_dashboards(self, principal: Principal) -> list[Dashboard]:
        return [
            Dashboard(id=d.id, title=d.title, description=d.description, platform=d.platform)
            for d in await self._allowed(principal)
        ]

    async def embed(self, principal: Principal, dashboard_id: str) -> Embed:
        d = await self._get(principal, dashboard_id)
        info = await self._client.get_embed(d.platform, d.external_id)
        return Embed(
            type=info.type,
            embed_url=info.embed_url,
            embed_token=info.embed_token,
            expires_at=info.expires_at.isoformat() if info.expires_at else None,
        )

    async def demo_data(
        self, principal: Principal, dashboard_id: str, filters: GoldFilters
    ) -> ClassificationDemo | ResultsDemo:
        """Solo en modo mock (ADR-0010): en real se embebe Power BI y esto responde 404."""
        if self._settings.integrations_mode is not IntegrationsMode.MOCK:
            raise NotFoundError("La vista de demostración solo existe en modo mock")
        d = await self._get(principal, dashboard_id)
        if d.demo_report == "clasificacion":
            return await self.classification(filters)
        if d.demo_report == "resultados":
            return await self.results(filters)
        raise NotFoundError(f"El tablero '{dashboard_id}' no tiene vista de demostración")

    async def classification(self, filters: GoldFilters) -> ClassificationDemo:
        options = FilterOptions.model_validate(await self._gold.classification_options())
        rows = await self._gold.classification_by_month(filters)
        corte = max((int(r["anio_mes"]) for r in rows), default=None)
        snapshot = [r for r in rows if int(r["anio_mes"]) == corte]

        def total_by(key: str) -> dict[str, int]:
            out: dict[str, int] = defaultdict(int)
            for r in snapshot:
                out[r[key]] += int(r["value"])
            return dict(out)

        cross: dict[tuple[str, str], int] = defaultdict(int)
        for r in snapshot:
            cross[(r["linea"], r["nivel"])] += int(r["value"])
        monthly: dict[tuple[int, str], int] = defaultdict(int)
        for r in rows:
            monthly[(int(r["anio_mes"]), r["nivel"])] += int(r["value"])

        return ClassificationDemo(
            filters=filters,
            options=options,
            corte=corte,
            total=sum(int(r["value"]) for r in snapshot),
            por_nivel=_counts(total_by("nivel"), NIVELES),
            por_linea=_counts(total_by("linea")),
            por_tipo=_counts(total_by("tipo")),
            linea_por_nivel=[
                CrossCount(linea=linea, nivel=nivel, value=v)
                for (linea, nivel), v in sorted(cross.items())
            ],
            evolucion=[
                MonthCount(anio_mes=m, nivel=n, value=v)
                for (m, n), v in sorted(
                    monthly.items(),
                    key=lambda kv: (
                        kv[0][0],
                        NIVELES.index(kv[0][1]) if kv[0][1] in NIVELES else 9,
                    ),
                )
            ],
        )

    async def results(self, filters: GoldFilters) -> ResultsDemo:
        portfolios = await self._gold.results_portfolios()
        variables = [VariableResult.model_validate(r) for r in await self._gold.results(filters)]
        indicators = [i for i in await self.indicators(filters.portafolio) if i.tipo == "resultado"]
        return ResultsDemo(
            filters=GoldFilters(portafolio=filters.portafolio),
            options=FilterOptions(
                portafolios=portfolios, departamentos=[], mes_min=None, mes_max=None
            ),
            variables=variables,
            indicadores=indicators,
        )

    async def indicators(self, portafolio: int | None = None) -> list[Indicator]:
        values: dict[str, list[IndicatorValue]] = defaultdict(list)
        for r in await self._gold.indicator_values(portafolio):
            row: dict[str, Any] = dict(r)
            values[row.pop("codigo")].append(IndicatorValue.model_validate(row))
        return [
            Indicator(**d, valores=values.get(d["codigo"], []))
            for d in await self._gold.indicator_definitions()
        ]
