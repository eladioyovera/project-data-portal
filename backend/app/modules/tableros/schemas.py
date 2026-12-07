from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, Field, field_validator

from app.integrations.dashboards.port import DashboardPlatform, EmbedType

DemoReport = Literal["clasificacion", "resultados"]


class DashboardRecord(BaseModel):
    id: str
    title: str
    description: str
    platform: DashboardPlatform
    external_id: str
    allowed_roles: list[str]
    demo_report: DemoReport | None
    position: int = 0


class Dashboard(BaseModel):
    id: str
    title: str
    description: str
    platform: DashboardPlatform


class Embed(BaseModel):
    type: EmbedType
    embed_url: str | None = None
    embed_token: str | None = None
    expires_at: str | None = None


Month = Annotated[int, Field(ge=200001, le=210012, description="AAAAMM")]


class GoldFilters(BaseModel):
    """Filtros de tableros y reportes (S-33): región = departamento; periodo = meses AAAAMM."""

    portafolio: int | None = Field(default=None, ge=2000, le=2100)
    departamento: str | None = Field(default=None, pattern=r"^[A-ZÁÉÍÓÚÑ ]{2,40}$")
    desde: Month | None = None
    hasta: Month | None = None

    @field_validator("desde", "hasta")
    @classmethod
    def _mes_valido(cls, v: int | None) -> int | None:
        if v is not None and not 1 <= v % 100 <= 12:
            raise ValueError("mes fuera de rango")
        return v


class Count(BaseModel):
    label: str
    value: int


class CrossCount(BaseModel):
    linea: str
    nivel: str
    value: int


class MonthCount(BaseModel):
    anio_mes: int
    nivel: str
    value: int


class FilterOptions(BaseModel):
    portafolios: list[int]
    departamentos: list[str]
    mes_min: int | None
    mes_max: int | None


class ClassificationDemo(BaseModel):
    kind: Literal["clasificacion"] = "clasificacion"
    filters: GoldFilters
    options: FilterOptions
    corte: int | None  # último mes del periodo: el estado se muestra a esa fecha
    total: int
    por_nivel: list[Count]
    por_linea: list[Count]
    por_tipo: list[Count]
    linea_por_nivel: list[CrossCount]
    evolucion: list[MonthCount]


class VariableResult(BaseModel):
    portafolio: int
    variable_codigo: str
    variable_nombre: str
    unidad: str
    emprendimientos: int
    promedio_base: float
    promedio_salida: float
    cambio_absoluto: float
    cambio_porcentual: float | None


class IndicatorValue(BaseModel):
    portafolio: int
    valor: float | None
    numerador: float | None = None
    denominador: float | None = None
    emprendimientos: int | None = None
    fecha_corte: date | None


class Indicator(BaseModel):
    codigo: str
    nombre: str
    tipo: str
    formula: str
    fuente: str
    periodicidad: str
    responsable: str
    unidad: str
    valores: list[IndicatorValue]


class ResultsDemo(BaseModel):
    kind: Literal["resultados"] = "resultados"
    filters: GoldFilters
    options: FilterOptions
    variables: list[VariableResult]
    indicadores: list[Indicator]
