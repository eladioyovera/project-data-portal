"""Mock de orquestación con datos sintéticos.

Una ejecución lanzada con `trigger` avanza en el tiempo: queued → in_progress → succeeded
(o failed para pipelines marcados como inestables) según `run_duration_seconds`.
"""

import itertools
import random
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Any

from app.core.errors import NotFoundError
from app.integrations.pipelines.port import (
    PipelineInfo,
    PipelinePlatform,
    RunError,
    RunInfo,
    RunStatus,
)

Clock = Callable[[], datetime]

_PIPELINES = [
    PipelineInfo(
        id="pl_sgp_usuarios",
        name="SGP - Usuarios y hogares",
        source="SGP",
        platform=PipelinePlatform.ADF,
        description="Extrae usuarios y hogares del SGP hacia bronze",
    ),
    PipelineInfo(
        id="pl_sgp_proyectos",
        name="SGP - Proyectos y núcleos ejecutores",
        source="SGP",
        platform=PipelinePlatform.ADF,
        description="Extrae proyectos, núcleos ejecutores y desembolsos",
    ),
    PipelineInfo(
        id="pl_excel_linea_base",
        name="Excel - Línea base y salida",
        source="Excel",
        platform=PipelinePlatform.ADF,
        description="Carga los instrumentos de línea base y salida",
    ),
    PipelineInfo(
        id="pl_drive_emprendimientos",
        name="Drive - Seguimiento de emprendimientos",
        source="Drive",
        platform=PipelinePlatform.ADF,
        description="Carga hojas de seguimiento de emprendimientos desde Drive",
    ),
    PipelineInfo(
        id="job_dbt_build",
        name="dbt - bronze → silver → gold",
        source="dbt",
        platform=PipelinePlatform.DATABRICKS_JOB,
        description="Transformaciones y tests de calidad con dbt",
    ),
]

# Pipeline que falla en el historial sintético y al lanzarse, para mostrar el semáforo rojo.
_UNSTABLE = {"pl_drive_emprendimientos"}
# Pipeline cuya última ejecución fue hace días, para mostrar el semáforo ámbar (datos no frescos).
_LAST_RUN_DAYS_AGO = {"pl_excel_linea_base": 3}
_ERROR = RunError(
    activity="CopyFromDrive",
    message="Columna 'nivel_avance' no encontrada en la hoja 'Seguimiento'",
)


def _now() -> datetime:
    return datetime.now(UTC)


class MockPipelineClient:
    def __init__(
        self, run_duration_seconds: float = 8.0, clock: Clock = _now, seed: int = 2026
    ) -> None:
        self._duration = timedelta(seconds=run_duration_seconds)
        self._clock = clock
        self._pipelines = {p.id: p for p in _PIPELINES}
        self._runs: dict[str, list[RunInfo]] = {p.id: [] for p in _PIPELINES}
        self._ids = itertools.count(1)
        self._seed_history(random.Random(seed))  # noqa: S311 - datos sintéticos, no criptografía

    def _seed_history(self, rng: random.Random) -> None:
        now = self._clock()
        for pipeline_id, runs in self._runs.items():
            for day in range(10, _LAST_RUN_DAYS_AGO.get(pipeline_id, 1) - 1, -1):
                # Ejecución diaria anclada a la hora actual (la más reciente, hace 3 h), para que
                # el semáforo no dependa de la hora del día en que se consulta.
                started = (now - timedelta(days=day - 1, hours=3)).replace(second=0, microsecond=0)
                failed = pipeline_id in _UNSTABLE and day <= 2
                runs.insert(
                    0,
                    RunInfo(
                        run_id=f"hist-{pipeline_id}-{day}",
                        pipeline_id=pipeline_id,
                        status=RunStatus.FAILED if failed else RunStatus.SUCCEEDED,
                        started_at=started,
                        ended_at=started + timedelta(minutes=rng.randint(3, 25)),
                        rows_loaded=None if failed else rng.randint(1_000, 20_000),
                        error=_ERROR if failed else None,
                    ),
                )

    def _pipeline(self, pipeline_id: str) -> PipelineInfo:
        try:
            return self._pipelines[pipeline_id]
        except KeyError:
            raise NotFoundError(f"Pipeline '{pipeline_id}' no existe") from None

    def _advance(self, run: RunInfo) -> RunInfo:
        """Calcula el estado de una ejecución simulada según el tiempo transcurrido."""
        if run.status.finished:
            return run
        elapsed = self._clock() - run.started_at
        if elapsed >= self._duration:
            failed = run.pipeline_id in _UNSTABLE
            return run.model_copy(
                update={
                    "status": RunStatus.FAILED if failed else RunStatus.SUCCEEDED,
                    "ended_at": run.started_at + self._duration,
                    "rows_loaded": None if failed else 12_345,
                    "error": _ERROR if failed else None,
                }
            )
        if elapsed >= self._duration / 4:
            return run.model_copy(update={"status": RunStatus.IN_PROGRESS})
        return run

    def _refresh(self, pipeline_id: str) -> list[RunInfo]:
        runs = [self._advance(r) for r in self._runs[pipeline_id]]
        self._runs[pipeline_id] = runs
        return runs

    async def list_pipelines(self) -> list[PipelineInfo]:
        return list(self._pipelines.values())

    async def get_pipeline(self, pipeline_id: str) -> PipelineInfo:
        return self._pipeline(pipeline_id)

    async def get_runs(self, pipeline_id: str, limit: int = 20) -> list[RunInfo]:
        self._pipeline(pipeline_id)
        return self._refresh(pipeline_id)[:limit]

    async def get_run(self, pipeline_id: str, run_id: str) -> RunInfo:
        self._pipeline(pipeline_id)
        for run in self._refresh(pipeline_id):
            if run.run_id == run_id:
                return run
        raise NotFoundError(f"Ejecución '{run_id}' no existe en '{pipeline_id}'")

    async def trigger(self, pipeline_id: str, parameters: dict[str, Any] | None = None) -> RunInfo:
        self._pipeline(pipeline_id)
        run = RunInfo(
            run_id=f"mock-run-{next(self._ids):05d}",
            pipeline_id=pipeline_id,
            status=RunStatus.QUEUED,
            started_at=self._clock(),
            parameters=parameters or {},
        )
        self._runs[pipeline_id].insert(0, run)
        return self._advance(run)

    async def ping(self) -> bool:
        return True
