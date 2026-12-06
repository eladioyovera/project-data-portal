from datetime import datetime
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints

from app.integrations.pipelines.port import PipelinePlatform, RunError, RunInfo, RunStatus


class TrafficLight(StrEnum):
    """Semáforo por fuente (RF-04)."""

    OK = "ok"  # verde: última ejecución exitosa y reciente
    WARNING = "warning"  # ámbar: sin éxito reciente o última ejecución cancelada
    ERROR = "error"  # rojo: última ejecución fallida
    UNKNOWN = "unknown"  # sin datos


class StatusSnapshot(BaseModel):
    """Estado calculado de un pipeline; es lo que se guarda en la caché."""

    pipeline_id: str
    pipeline_name: str
    source_name: str
    status: TrafficLight
    running: bool
    last_success: datetime | None
    rows_loaded: int | None
    last_error: str | None
    captured_at: datetime


class PipelineStatusItem(BaseModel):
    id: str
    name: str
    source: str
    status: TrafficLight
    running: bool
    last_success: datetime | None
    rows_loaded: int | None
    last_error: str | None
    captured_at: datetime
    stale: bool = Field(description="La captura es más antigua de lo esperado (RNF-16)")


class PipelineDetail(PipelineStatusItem):
    platform: PipelinePlatform
    description: str


class RunItem(BaseModel):
    run_id: str
    pipeline_id: str
    status: RunStatus
    started_at: datetime
    ended_at: datetime | None
    duration_seconds: float | None
    rows_loaded: int | None
    error: RunError | None

    @classmethod
    def from_run(cls, run: RunInfo) -> "RunItem":
        return cls(
            run_id=run.run_id,
            pipeline_id=run.pipeline_id,
            status=run.status,
            started_at=run.started_at,
            ended_at=run.ended_at,
            duration_seconds=run.duration_seconds,
            rows_loaded=run.rows_loaded,
            error=run.error,
        )


ParamKey = Annotated[str, StringConstraints(pattern=r"^[A-Za-z_][A-Za-z0-9_]{0,63}$")]
ParamValue = str | int | float | bool


class TriggerRequest(BaseModel):
    """Parámetros opcionales de la ejecución (RF-06)."""

    parameters: dict[ParamKey, ParamValue] = Field(default_factory=dict, max_length=20)
