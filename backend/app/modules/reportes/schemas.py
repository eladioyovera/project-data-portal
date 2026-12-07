from typing import Literal

from pydantic import BaseModel

from app.modules.tableros import GoldFilters

ReportId = Literal["clasificacion", "resultados", "indicadores"]


class ExportRequest(BaseModel):
    report: ReportId
    format: Literal["xlsx"] = "xlsx"  # PDF en H2 (RF-21)
    filters: GoldFilters = GoldFilters()
