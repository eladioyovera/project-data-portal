"""Casos de uso de pipelines (RF-04 a RF-07). El portal no mueve datos: lanza y lee estados."""

from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Any

from app.core.auth import Principal
from app.core.config import Settings
from app.core.errors import ExternalPlatformError
from app.core.logging import get_logger
from app.core.pagination import Page, PageParams
from app.integrations.pipelines.port import PipelineClient
from app.modules.auditoria import AuditAction, AuditLogger
from app.modules.pipelines.repository import StatusCacheRepository
from app.modules.pipelines.schemas import (
    PipelineDetail,
    PipelineStatusItem,
    RunItem,
    StatusSnapshot,
)
from app.modules.pipelines.status import compute_status

logger = get_logger(__name__)

RUNS_FOR_STATUS = 20
MAX_HISTORY = 100


def _now() -> datetime:
    return datetime.now(UTC)


class PipelineService:
    def __init__(
        self,
        client: PipelineClient,
        cache: StatusCacheRepository,
        settings: Settings,
        clock: Callable[[], datetime] = _now,
    ) -> None:
        self._client = client
        self._cache = cache
        self._stale_after = timedelta(hours=settings.pipeline_stale_hours)
        # Una captura se considera vieja si se saltó más de dos ciclos de actualización (RNF-13).
        self._capture_max_age = timedelta(seconds=2 * settings.pipeline_status_refresh_seconds + 15)
        self._clock = clock

    # ------------------------------------------------------------------ caché de estados
    async def _snapshot(self, pipeline_id: str) -> StatusSnapshot:
        pipeline = await self._client.get_pipeline(pipeline_id)
        runs = await self._client.get_runs(pipeline_id, RUNS_FOR_STATUS)
        return compute_status(pipeline, runs, self._clock(), self._stale_after)

    async def compute_all(self) -> list[StatusSnapshot]:
        """Estado en vivo desde la plataforma de orquestación."""
        now = self._clock()
        snapshots = []
        for pipeline in await self._client.list_pipelines():
            runs = await self._client.get_runs(pipeline.id, RUNS_FOR_STATUS)
            snapshots.append(compute_status(pipeline, runs, now, self._stale_after))
        return snapshots

    async def refresh_cache(self) -> list[StatusSnapshot]:
        """Tarea periódica (RNF-13). Si la plataforma falla, la caché conserva lo último."""
        snapshots = await self.compute_all()
        await self._cache.upsert(snapshots)
        return snapshots

    async def _refresh_one_quietly(self, pipeline_id: str) -> None:
        try:
            await self._cache.upsert([await self._snapshot(pipeline_id)])
        except Exception as exc:
            logger.warning(
                "cache_no_actualizada",
                extra={"pipeline_id": pipeline_id, "error_type": type(exc).__name__},
            )

    def _item(self, s: StatusSnapshot) -> PipelineStatusItem:
        return PipelineStatusItem(
            id=s.pipeline_id,
            name=s.pipeline_name,
            source=s.source_name,
            status=s.status,
            running=s.running,
            last_success=s.last_success,
            rows_loaded=s.rows_loaded,
            last_error=s.last_error,
            captured_at=s.captured_at,
            stale=self._clock() - s.captured_at > self._capture_max_age,
        )

    # ------------------------------------------------------------------ casos de uso
    async def list_status(self) -> list[PipelineStatusItem]:
        """RF-04 desde la caché (RNF-12). Degradación controlada (RNF-16):
        caché vacía → se calcula y guarda; base caída → estado en vivo desde la plataforma."""
        try:
            snapshots = await self._cache.list_all()
            if not snapshots:
                snapshots = await self.refresh_cache()
        except ExternalPlatformError:
            raise
        except Exception as exc:
            logger.warning("cache_no_disponible", extra={"error_type": type(exc).__name__})
            snapshots = await self.compute_all()
        return [self._item(s) for s in snapshots]

    async def detail(self, pipeline_id: str) -> PipelineDetail:
        pipeline = await self._client.get_pipeline(pipeline_id)  # 404 si no existe
        try:
            snapshot = await self._cache.get(pipeline_id)
        except Exception:
            snapshot = None
        snapshot = snapshot or await self._snapshot(pipeline_id)
        return PipelineDetail(
            **self._item(snapshot).model_dump(),
            platform=pipeline.platform,
            description=pipeline.description,
        )

    async def runs(self, pipeline_id: str, page: PageParams) -> Page[RunItem]:
        """RF-05: historial, más reciente primero."""
        runs = await self._client.get_runs(pipeline_id, MAX_HISTORY)
        selected = runs[page.offset : page.offset + page.page_size]
        return Page[RunItem](
            items=[RunItem.from_run(r) for r in selected],
            total=len(runs),
            page=page.page,
            page_size=page.page_size,
        )

    async def run(self, pipeline_id: str, run_id: str) -> RunItem:
        """RF-07: estado y error de una ejecución."""
        return RunItem.from_run(await self._client.get_run(pipeline_id, run_id))

    async def trigger(
        self,
        principal: Principal,
        pipeline_id: str,
        parameters: dict[str, Any],
        audit: AuditLogger,
    ) -> RunItem:
        """RF-06. Auditoría fail-closed (ADR-0017): primero el evento, luego la ejecución."""
        await self._client.get_pipeline(pipeline_id)  # 404 antes de auditar
        await audit.registrar(
            principal,
            AuditAction.PIPELINE_RUN,
            resource_type="pipeline",
            resource_id=pipeline_id,
            details={"parameters": parameters},
        )
        run = await self._client.trigger(pipeline_id, parameters)
        logger.info("pipeline_lanzado", extra={"pipeline_id": pipeline_id, "run_id": run.run_id})
        await self._refresh_one_quietly(pipeline_id)
        return RunItem.from_run(run)
