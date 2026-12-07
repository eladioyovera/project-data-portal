"""Exportación de reportes (RF-21, ADR-0022): solo reportes definidos sobre gold, con los
filtros de la vista, auditada antes de entregar el archivo."""

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from app.core.auth import Principal
from app.core.errors import AppError
from app.modules.auditoria import AuditAction, AuditLogger
from app.modules.reportes.excel import Column, build_workbook
from app.modules.reportes.schemas import ExportRequest, ReportId
from app.modules.tableros import GoldFilters, GoldRepository, Indicator

MAX_ROWS = 50_000
XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

TITLES: dict[ReportId, tuple[str, str]] = {
    "clasificacion": (
        "Clasificación de emprendimientos",
        "gold.mart_emprendimientos_clasificacion",
    ),
    "resultados": ("Línea base y salida por portafolio", "gold.mart_resultados_portafolio"),
    "indicadores": (
        "Indicadores operativos y de resultado",
        "gold.ind_operativos, gold.ind_resultado, gold.ref_indicador_definicion",
    ),
}

COLUMNS: dict[ReportId, list[Column]] = {
    "clasificacion": [
        Column("anio_mes", "Mes (AAAAMM)", "0", 14),
        Column("portafolio", "Portafolio", "0", 12),
        Column("departamento", "Región", width=16),
        Column("linea", "Línea", width=18),
        Column("tipo", "Tipo", width=14),
        Column("nivel_avance", "Nivel de avance", width=16),
        Column("emprendimientos", "Emprendimientos", "#,##0", 16),
    ],
    "resultados": [
        Column("portafolio", "Portafolio", "0", 12),
        Column("variable_nombre", "Variable", width=32),
        Column("unidad", "Unidad", width=12),
        Column("emprendimientos", "Emprendimientos", "#,##0", 16),
        Column("promedio_base", "Promedio línea base", "#,##0.00", 18),
        Column("promedio_salida", "Promedio línea de salida", "#,##0.00", 20),
        Column("cambio_absoluto", "Cambio absoluto", "#,##0.00", 16),
        Column("cambio_porcentual", "Cambio %", "0.00", 12),
    ],
    "indicadores": [
        Column("codigo", "Código", width=10),
        Column("nombre", "Indicador", width=32),
        Column("tipo", "Tipo", width=12),
        Column("portafolio", "Portafolio", "0", 12),
        Column("valor", "Valor", "#,##0.00", 12),
        Column("unidad", "Unidad", width=10),
        Column("formula", "Fórmula", width=40),
        Column("fuente", "Fuente", width=30),
        Column("periodicidad", "Periodicidad", width=14),
        Column("fecha_corte", "Fecha de corte", "yyyy-mm-dd", 14),
    ],
}


class ReportTooLargeError(AppError):
    status_code = 422
    code = "REPORT_TOO_LARGE"


@dataclass(frozen=True)
class ExportedFile:
    filename: str
    media_type: str
    content: bytes
    rows: int


def _describe(filters: GoldFilters, report: ReportId) -> str:
    parts = []
    if filters.portafolio is not None:
        parts.append(f"portafolio {filters.portafolio}")
    if report == "clasificacion":
        if filters.departamento:
            parts.append(f"región {filters.departamento}")
        if filters.desde is not None:
            parts.append(f"desde {filters.desde}")
        if filters.hasta is not None:
            parts.append(f"hasta {filters.hasta}")
    return ", ".join(parts) or "sin filtros"


def _effective(filters: GoldFilters, report: ReportId) -> GoldFilters:
    """Solo los filtros que el reporte usa, para auditar exactamente lo aplicado."""
    if report == "clasificacion":
        return filters
    return GoldFilters(portafolio=filters.portafolio)


def _indicator_rows(indicators: list[Indicator]) -> list[dict[str, Any]]:
    rows = []
    for ind in indicators:
        base = ind.model_dump(exclude={"valores"})
        if not ind.valores:
            rows.append(base)  # indicador definido aún sin valores
        rows.extend({**base, **v.model_dump()} for v in ind.valores)
    return rows


class ReportService:
    def __init__(self, gold: GoldRepository, clock: Any = None) -> None:
        self._gold = gold
        self._clock = clock or (lambda: datetime.now(UTC))

    async def _rows(
        self, request: ExportRequest, indicators: list[Indicator]
    ) -> list[dict[str, Any]]:
        if request.report == "clasificacion":
            rows = await self._gold.classification_detail(request.filters, MAX_ROWS + 1)
        elif request.report == "resultados":
            rows = await self._gold.results(request.filters)
        else:
            rows = _indicator_rows(indicators)
        if len(rows) > MAX_ROWS:
            raise ReportTooLargeError(
                f"El reporte supera {MAX_ROWS:,} filas; acote los filtros".replace(",", " ")
            )
        return [dict(r) for r in rows]

    async def export(
        self,
        principal: Principal,
        request: ExportRequest,
        audit: AuditLogger,
        indicators: list[Indicator],
    ) -> ExportedFile:
        filters = _effective(request.filters, request.report)
        request = request.model_copy(update={"filters": filters})
        rows = await self._rows(request, indicators)
        # Fail-closed (ADR-0017): sin registro no hay archivo.
        await audit.registrar(
            principal,
            AuditAction.REPORT_EXPORT,
            resource_type="report",
            resource_id=request.report,
            details={
                "formato": request.format,
                "filtros": filters.model_dump(exclude_none=True),
                "filas": len(rows),
            },
        )
        now = self._clock()
        title, source = TITLES[request.report]
        content = build_workbook(
            title,
            COLUMNS[request.report],
            rows,
            about=[
                ("Reporte", title),
                ("Fuente", source),
                ("Filtros", _describe(filters, request.report)),
                ("Filas", str(len(rows))),
                ("Exportado por", principal.name),
                ("Exportado el", now.isoformat(timespec="seconds")),
                ("Datos", "Sintéticos (demostración H1). No son datos reales de FONCODES."),
            ],
        )
        stamp = now.strftime("%Y%m%d-%H%M")
        return ExportedFile(
            filename=f"dark-{request.report}-{stamp}.xlsx",
            media_type=XLSX,
            content=content,
            rows=len(rows),
        )
