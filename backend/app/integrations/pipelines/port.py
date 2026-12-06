"""Puerto de orquestación: Azure Data Factory y Databricks Jobs (RF-04 a RF-07)."""

from datetime import datetime
from enum import StrEnum
from typing import Any, Protocol

from pydantic import BaseModel


class RunStatus(StrEnum):
    QUEUED = "queued"
    IN_PROGRESS = "in_progress"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"

    @property
    def finished(self) -> bool:
        return self in {RunStatus.SUCCEEDED, RunStatus.FAILED, RunStatus.CANCELLED}


class PipelinePlatform(StrEnum):
    ADF = "adf"
    DATABRICKS_JOB = "databricks_job"


class PipelineInfo(BaseModel):
    id: str
    name: str
    source: str  # fuente de datos que alimenta: SGP, Excel, Drive, Correo, dbt
    platform: PipelinePlatform
    description: str = ""


class RunError(BaseModel):
    activity: str
    message: str


class RunInfo(BaseModel):
    run_id: str
    pipeline_id: str
    status: RunStatus
    started_at: datetime
    ended_at: datetime | None = None
    rows_loaded: int | None = None
    error: RunError | None = None
    parameters: dict[str, Any] = {}

    @property
    def duration_seconds(self) -> float | None:
        if self.ended_at is None:
            return None
        return (self.ended_at - self.started_at).total_seconds()


class PipelineClient(Protocol):
    async def list_pipelines(self) -> list[PipelineInfo]: ...

    async def get_pipeline(self, pipeline_id: str) -> PipelineInfo:
        """Lanza NotFoundError si no existe."""
        ...

    async def get_runs(self, pipeline_id: str, limit: int = 20) -> list[RunInfo]:
        """Ejecuciones más recientes primero."""
        ...

    async def get_run(self, pipeline_id: str, run_id: str) -> RunInfo:
        """Lanza NotFoundError si no existe."""
        ...

    async def trigger(self, pipeline_id: str, parameters: dict[str, Any] | None = None) -> RunInfo:
        """Lanza una ejecución y devuelve su estado inicial."""
        ...

    async def ping(self) -> bool:
        """True si la plataforma responde."""
        ...
