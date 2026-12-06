"""RF-04: reglas del semáforo."""

from datetime import UTC, datetime, timedelta
from typing import Any

from app.integrations.pipelines.port import (
    PipelineInfo,
    PipelinePlatform,
    RunError,
    RunInfo,
    RunStatus,
)
from app.modules.pipelines.schemas import TrafficLight
from app.modules.pipelines.status import compute_status

NOW = datetime(2026, 12, 6, 12, 0, tzinfo=UTC)
STALE = timedelta(hours=26)
P = PipelineInfo(id="pl", name="Pipeline", source="SGP", platform=PipelinePlatform.ADF)


def run(status: RunStatus, hours_ago: float, rows: int | None = 100, **kw: Any) -> RunInfo:
    started = NOW - timedelta(hours=hours_ago)
    ended = None if not status.finished else started + timedelta(minutes=5)
    return RunInfo(
        run_id=f"r{hours_ago}",
        pipeline_id="pl",
        status=status,
        started_at=started,
        ended_at=ended,
        rows_loaded=rows,
        **kw,
    )


def test_sin_ejecuciones_es_desconocido():
    s = compute_status(P, [], NOW, STALE)
    assert s.status is TrafficLight.UNKNOWN and s.last_success is None


def test_exito_reciente_es_verde():
    s = compute_status(P, [run(RunStatus.SUCCEEDED, 2)], NOW, STALE)
    assert s.status is TrafficLight.OK and s.rows_loaded == 100


def test_exito_antiguo_es_ambar():
    s = compute_status(P, [run(RunStatus.SUCCEEDED, 72)], NOW, STALE)
    assert s.status is TrafficLight.WARNING


def test_ultima_fallida_es_rojo_con_error_y_conserva_ultimo_exito():
    err = RunError(activity="CopyFromDrive", message="columna faltante")
    runs = [run(RunStatus.FAILED, 1, rows=None, error=err), run(RunStatus.SUCCEEDED, 25, rows=7)]
    s = compute_status(P, runs, NOW, STALE)
    assert s.status is TrafficLight.ERROR
    assert s.last_error == "CopyFromDrive: columna faltante"
    assert s.rows_loaded == 7 and s.last_success is not None


def test_cancelada_es_ambar():
    assert (
        compute_status(P, [run(RunStatus.CANCELLED, 1)], NOW, STALE).status is TrafficLight.WARNING
    )


def test_en_curso_no_cambia_el_color_pero_se_marca():
    runs = [run(RunStatus.IN_PROGRESS, 0.1), run(RunStatus.SUCCEEDED, 3)]
    s = compute_status(P, runs, NOW, STALE)
    assert s.status is TrafficLight.OK and s.running


def test_error_largo_se_trunca():
    err = RunError(activity="A", message="x" * 2000)
    s = compute_status(P, [run(RunStatus.FAILED, 1, error=err)], NOW, STALE)
    assert s.last_error is not None and len(s.last_error) == 500
