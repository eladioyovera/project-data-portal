import Link from "next/link";

import { getCurrentUser, hasAnyRole } from "@/shared/auth/current-user";
import { formatDateTime, formatNumber } from "@/shared/ui/format";

import { getPipelines } from "../api";
import { OPERATOR_ROLES } from "../types";
import { TrafficLightBadge } from "./PipelineStatusBadge";

/** Semáforo por fuente (RF-04). Los operadores ven además el enlace al detalle. */
export async function StatusTable() {
  const [{ items }, user] = await Promise.all([getPipelines(), getCurrentUser()]);
  const canOperate = hasAnyRole(user, OPERATOR_ROLES);
  const capturedAt = items.map((i) => i.captured_at).sort()[0];
  const stale = items.some((i) => i.stale);

  return (
    <section className="card" aria-labelledby="semaforo-titulo">
      <h2 id="semaforo-titulo">Semáforo por fuente</h2>
      {stale && (
        <p className="notice" role="status">
          No se pudo actualizar el estado recientemente. Se muestra la última información conocida.
        </p>
      )}
      <table className="table" data-testid="pipelines-table">
        <thead>
          <tr>
            <th scope="col">Fuente</th>
            <th scope="col">Pipeline</th>
            <th scope="col">Estado</th>
            <th scope="col">Último éxito</th>
            <th scope="col" className="num">
              Filas cargadas
            </th>
            <th scope="col">Último error</th>
          </tr>
        </thead>
        <tbody>
          {items.map((p) => (
            <tr key={p.id} data-testid={`pipeline-${p.id}`} data-status={p.status}>
              <td>{p.source}</td>
              <td>{canOperate ? <Link href={`/pipelines/${p.id}`}>{p.name}</Link> : p.name}</td>
              <td>
                <TrafficLightBadge status={p.status} />
                {p.running && <span className="tag">En ejecución</span>}
              </td>
              <td className="figure">{formatDateTime(p.last_success)}</td>
              <td className="num">{formatNumber(p.rows_loaded)}</td>
              <td className="error-cell">{p.last_error ?? "—"}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="muted small">
        Estado capturado: <span className="figure">{formatDateTime(capturedAt)}</span>
      </p>
    </section>
  );
}
