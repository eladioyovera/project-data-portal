import Link from "next/link";
import { Suspense } from "react";

import { BackendError } from "@/shared/api/backend";
import { formatDateTime, formatDuration, formatNumber } from "@/shared/ui/format";
import { SubmitButton } from "@/shared/ui/SubmitButton";

import { launchPipeline } from "../actions";
import { getPipeline, getRuns } from "../api";
import { RunStatusBadge, TrafficLightBadge } from "./PipelineStatusBadge";

type Props = {
  params: Promise<{ id: string }>;
  searchParams: Promise<Record<string, string | string[] | undefined>>;
};

const ERRORS: Record<string, string> = {
  AUDIT_UNAVAILABLE: "No se pudo registrar la auditoría; la ejecución no se lanzó.",
  FORBIDDEN: "Su rol no permite lanzar pipelines.",
  EXTERNAL_PLATFORM_UNAVAILABLE: "La plataforma de orquestación no respondió.",
};

async function Detail({ params, searchParams }: Props) {
  const [{ id }, query] = await Promise.all([params, searchParams]);
  const page = Math.max(1, Number(query.page) || 1);
  const errorCode = typeof query.error === "string" ? query.error : null;

  let pipeline;
  try {
    pipeline = await getPipeline(id);
  } catch (error) {
    if (error instanceof BackendError && error.status === 404) {
      return <p role="alert">El pipeline «{id}» no existe.</p>;
    }
    throw error;
  }
  const runs = await getRuns(id, page);
  const pages = Math.max(1, Math.ceil(runs.total / runs.page_size));

  return (
    <>
      <p>
        <Link href="/pipelines">← Pipelines</Link>
      </p>
      <h1>{pipeline.name}</h1>
      <p className="lead">{pipeline.description}</p>

      {errorCode && (
        <p className="notice" role="alert">
          {ERRORS[errorCode] ?? "No se pudo lanzar la ejecución."}
        </p>
      )}

      <section className="card">
        <dl className="facts">
          <dt>Fuente</dt>
          <dd>{pipeline.source}</dd>
          <dt>Estado</dt>
          <dd>
            <TrafficLightBadge status={pipeline.status} />
            {pipeline.running && <span className="tag">En ejecución</span>}
          </dd>
          <dt>Último éxito</dt>
          <dd className="figure">{formatDateTime(pipeline.last_success)}</dd>
          <dt>Filas cargadas</dt>
          <dd className="figure">{formatNumber(pipeline.rows_loaded)}</dd>
          {pipeline.last_error && (
            <>
              <dt>Último error</dt>
              <dd className="error-cell">{pipeline.last_error}</dd>
            </>
          )}
        </dl>
        <form action={launchPipeline}>
          <input type="hidden" name="pipelineId" value={pipeline.id} />
          <SubmitButton pendingText="Lanzando…">Ejecutar ahora</SubmitButton>
        </form>
      </section>

      <section className="card" aria-labelledby="historial-titulo">
        <h2 id="historial-titulo">Historial de ejecuciones</h2>
        <table className="table" data-testid="runs-table">
          <thead>
            <tr>
              <th scope="col">Inicio</th>
              <th scope="col">Duración</th>
              <th scope="col">Estado</th>
              <th scope="col" className="num">
                Filas
              </th>
              <th scope="col">Detalle</th>
            </tr>
          </thead>
          <tbody>
            {runs.items.map((r) => (
              <tr key={r.run_id}>
                <td className="figure">{formatDateTime(r.started_at)}</td>
                <td className="figure">{formatDuration(r.duration_seconds)}</td>
                <td>
                  <RunStatusBadge status={r.status} />
                </td>
                <td className="num">{formatNumber(r.rows_loaded)}</td>
                <td>
                  <Link href={`/pipelines/${pipeline.id}/ejecuciones/${r.run_id}`}>Ver</Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        <nav className="pager" aria-label="Paginación del historial">
          {page > 1 && (
            <Link href={`/pipelines/${pipeline.id}?page=${page - 1}`}>← Anteriores</Link>
          )}
          <span>
            Página {page} de {pages}
          </span>
          {page < pages && (
            <Link href={`/pipelines/${pipeline.id}?page=${page + 1}`}>Siguientes →</Link>
          )}
        </nav>
      </section>
    </>
  );
}

export function PipelineDetailPage(props: Props) {
  return (
    <Suspense fallback={<p aria-busy="true">Cargando el pipeline…</p>}>
      <Detail {...props} />
    </Suspense>
  );
}
