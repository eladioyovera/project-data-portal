"""Cálculo del semáforo de un pipeline a partir de sus ejecuciones (RF-04). Función pura."""

from datetime import datetime, timedelta

from app.integrations.pipelines.port import PipelineInfo, RunInfo, RunStatus
from app.modules.pipelines.schemas import StatusSnapshot, TrafficLight

MAX_ERROR_LENGTH = 500


def compute_status(
    pipeline: PipelineInfo, runs: list[RunInfo], now: datetime, stale_after: timedelta
) -> StatusSnapshot:
    """`runs` ordenadas de la más reciente a la más antigua.

    - error: la última ejecución terminada falló.
    - warning: la última terminada fue cancelada, o el último éxito supera `stale_after`.
    - ok: la última terminada fue exitosa y reciente.
    - unknown: no hay ejecuciones terminadas.
    """
    finished = [r for r in runs if r.status.finished]
    last_success = next((r for r in finished if r.status is RunStatus.SUCCEEDED), None)
    last = finished[0] if finished else None

    last_error: str | None = None
    if last is None:
        status = TrafficLight.UNKNOWN
    elif last.status is RunStatus.FAILED:
        status = TrafficLight.ERROR
        if last.error:
            last_error = f"{last.error.activity}: {last.error.message}"[:MAX_ERROR_LENGTH]
    elif last.status is RunStatus.CANCELLED:
        status = TrafficLight.WARNING
    elif now - (last.ended_at or last.started_at) > stale_after:
        status = TrafficLight.WARNING
    else:
        status = TrafficLight.OK

    return StatusSnapshot(
        pipeline_id=pipeline.id,
        pipeline_name=pipeline.name,
        source_name=pipeline.source,
        status=status,
        running=any(not r.status.finished for r in runs),
        last_success=(last_success.ended_at or last_success.started_at) if last_success else None,
        rows_loaded=last_success.rows_loaded if last_success else None,
        last_error=last_error,
        captured_at=now,
    )
