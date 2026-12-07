import Link from "next/link";
import { Suspense } from "react";

import { formatDateTime } from "@/shared/ui/format";

import { auditoriaModule } from "../module";
import { searchEvents } from "../api";
import { ACTIONS, parseAuditQuery, type AuditEvent, type AuditQuery } from "../types";

type SearchParams = Promise<Record<string, string | string[] | undefined>>;

function detail(e: AuditEvent): string {
  if (!e.details) return "—";
  return Object.entries(e.details)
    .map(([k, v]) => `${k}: ${typeof v === "object" ? JSON.stringify(v) : String(v)}`)
    .join(" · ");
}

function pageLink(query: AuditQuery, page: number): string {
  const p = new URLSearchParams();
  for (const [k, v] of Object.entries({ ...query, page })) if (v !== undefined) p.set(k, String(v));
  return `/auditoria?${p}`;
}

/** RF-23: consulta de eventos con filtros por usuario, acción y fechas. Solo lectura (RF-22). */
async function Events({ searchParams }: { searchParams: SearchParams }) {
  const query = parseAuditQuery(await searchParams);
  const data = await searchEvents(query);
  const pages = Math.max(1, Math.ceil(data.total / data.page_size));
  return (
    <>
      <form className="filters" method="get" action="/auditoria" aria-label="Filtros de auditoría">
        <label>
          Usuario (correo)
          <input
            type="email"
            name="email"
            defaultValue={query.email}
            placeholder="nombre@foncodes.gob.pe"
          />
        </label>
        <label>
          Acción
          <select name="action" defaultValue={query.action ?? ""}>
            <option value="">Todas</option>
            {Object.entries(ACTIONS).map(([id, label]) => (
              <option key={id} value={id}>
                {label}
              </option>
            ))}
          </select>
        </label>
        <label>
          Desde
          <input type="date" name="desde" defaultValue={query.desde} />
        </label>
        <label>
          Hasta
          <input type="date" name="hasta" defaultValue={query.hasta} />
        </label>
        <button type="submit" className="button">
          Filtrar
        </button>
      </form>
      <p className="muted small">
        {data.total} {data.total === 1 ? "evento" : "eventos"}, del más reciente al más antiguo. Los
        eventos no se pueden modificar ni borrar.
      </p>
      <div className="table-scroll" role="region" aria-label="Eventos de auditoría" tabIndex={0}>
        <table className="table" data-testid="audit-table">
          <thead>
            <tr>
              <th scope="col">Fecha</th>
              <th scope="col">Usuario</th>
              <th scope="col">Acción</th>
              <th scope="col">Recurso</th>
              <th scope="col">Detalle</th>
              <th scope="col">Correlación</th>
            </tr>
          </thead>
          <tbody>
            {data.items.map((e) => (
              <tr key={e.id} data-action={e.action}>
                <td className="figure small">{formatDateTime(e.occurred_at)}</td>
                <td className="small">{e.user_email ?? e.user_oid}</td>
                <td className="small">{ACTIONS[e.action] ?? e.action}</td>
                <td className="mono small">
                  {e.resource_type
                    ? `${e.resource_type}${e.resource_id ? `/${e.resource_id}` : ""}`
                    : "—"}
                </td>
                <td className="small">{detail(e)}</td>
                <td className="mono small muted">{e.correlation_id?.slice(0, 8) ?? "—"}</td>
              </tr>
            ))}
            {data.items.length === 0 && (
              <tr>
                <td colSpan={6} className="muted">
                  Ningún evento coincide con los filtros.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
      {pages > 1 && (
        <nav className="pager" aria-label="Paginación de eventos">
          {query.page > 1 && <Link href={pageLink(query, query.page - 1)}>← Más recientes</Link>}
          <span>
            Página {query.page} de {pages}
          </span>
          {query.page < pages && <Link href={pageLink(query, query.page + 1)}>Más antiguos →</Link>}
        </nav>
      )}
    </>
  );
}

export function AuditoriaPage({ searchParams }: { searchParams: SearchParams }) {
  return (
    <>
      <h1>{auditoriaModule.title}</h1>
      <p className="lead">{auditoriaModule.description}</p>
      <Suspense fallback={<p aria-busy="true">Consultando el registro de auditoría…</p>}>
        <Events searchParams={searchParams} />
      </Suspense>
    </>
  );
}
