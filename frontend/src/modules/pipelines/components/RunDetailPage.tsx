import Link from "next/link";
import { Suspense } from "react";

import { BackendError } from "@/shared/api/backend";
import { AutoRefresh } from "@/shared/ui/AutoRefresh";
import { formatDateTime, formatDuration, formatNumber } from "@/shared/ui/format";

import { getRun } from "../api";
import { FINISHED } from "../types";
import { RunStatusBadge } from "./PipelineStatusBadge";

type Props = {
  params: Promise<{ id: string; runId: string }>;
  searchParams: Promise<Record<string, string | string[] | undefined>>;
};

async function Run({ params, searchParams }: Props) {
  const [{ id, runId }, query] = await Promise.all([params, searchParams]);
  let run;
  try {
    run = await getRun(id, runId);
  } catch (error) {
    if (error instanceof BackendError && error.status === 404) {
      return <p role="alert">La ejecución «{runId}» no existe.</p>;
    }
    throw error;
  }
  const finished = FINISHED.has(run.status);

  return (
    <>
      <p>
        <Link href={`/pipelines/${id}`}>← Volver al pipeline</Link>
      </p>
      <p className="kicker">Ejecución</p>
      <h1 className="mono">{run.run_id}</h1>
      {query.lanzada && (
        <p className="notice notice--ok" role="status" data-testid="run-launched">
          Ejecución lanzada. El estado se actualiza automáticamente.
        </p>
      )}
      <section className="card" aria-live="polite">
        <dl className="facts">
          <dt>Estado</dt>
          <dd data-testid="run-status" data-status={run.status}>
            <RunStatusBadge status={run.status} />
          </dd>
          <dt>Inicio</dt>
          <dd className="figure">{formatDateTime(run.started_at)}</dd>
          <dt>Fin</dt>
          <dd className="figure">{formatDateTime(run.ended_at)}</dd>
          <dt>Duración</dt>
          <dd className="figure">{formatDuration(run.duration_seconds)}</dd>
          <dt>Filas cargadas</dt>
          <dd className="figure">{formatNumber(run.rows_loaded)}</dd>
        </dl>
      </section>
      {run.error && (
        <section
          className="card card--error"
          aria-labelledby="error-titulo"
          data-testid="run-error"
        >
          <h2 id="error-titulo">Detalle del error</h2>
          <dl className="facts">
            <dt>Actividad</dt>
            <dd>{run.error.activity}</dd>
            <dt>Mensaje</dt>
            <dd className="error-cell">{run.error.message}</dd>
          </dl>
        </section>
      )}
      {!finished && <AutoRefresh seconds={3} />}
    </>
  );
}

export function RunDetailPage(props: Props) {
  return (
    <Suspense fallback={<p aria-busy="true">Cargando la ejecución…</p>}>
      <Run {...props} />
    </Suspense>
  );
}
