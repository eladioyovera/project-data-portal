import Link from "next/link";
import { Suspense } from "react";

import { formatDateTime, formatDuration, formatNumber } from "@/shared/ui/format";

import { getRuns, getTests } from "../api";
import { TEST_STATUSES, type TestStatus } from "../types";
import { qualityErrorMessage } from "./QualityError";
import { QualityHeader } from "./QualityHeader";
import { TEST_LABELS, TestStatusBadge } from "./TestStatusBadge";

type SearchParams = Promise<Record<string, string | string[] | undefined>>;

const one = (v: string | string[] | undefined) => (typeof v === "string" && v ? v : undefined);

/** RF-09: resultados de las pruebas de dbt de una ejecución (por defecto, la última; S-30). */
async function Tests({ searchParams }: { searchParams: SearchParams }) {
  const query = await searchParams;
  const status = TEST_STATUSES.find((s) => s === query.status) as TestStatus | undefined;
  const model = one(query.model);
  const invocationId = one(query.run);
  const page = Math.max(1, Number(query.page) || 1);

  let runs, tests;
  try {
    [runs, tests] = await Promise.all([getRuns(), getTests({ invocationId, status, model, page })]);
  } catch (error) {
    const message = qualityErrorMessage(error);
    if (message)
      return (
        <p role="alert" className="notice">
          {message}
        </p>
      );
    throw error;
  }
  if (!tests.run) {
    return <p className="notice">Aún no hay ejecuciones de dbt registradas.</p>;
  }
  const run = tests.run;
  const pages = Math.max(1, Math.ceil(tests.total / tests.page_size));
  const link = (p: number) => {
    const q = new URLSearchParams({ run: run.invocation_id, page: String(p) });
    if (status) q.set("status", status);
    if (model) q.set("model", model);
    return `/calidad?${q}`;
  };

  return (
    <>
      <section className="card" aria-labelledby="ejecucion-titulo">
        <h2 id="ejecucion-titulo">Ejecución del {formatDateTime(run.executed_at)}</h2>
        <dl className="stats">
          <div>
            <dt>Pruebas</dt>
            <dd className="figure">{formatNumber(run.total)}</dd>
          </div>
          <div>
            <dt>Aprobadas</dt>
            <dd className="figure">{formatNumber(run.passed)}</dd>
          </div>
          <div>
            <dt>Advertencias</dt>
            <dd className="figure">{formatNumber(run.warnings)}</dd>
          </div>
          <div>
            <dt>Fallidas</dt>
            <dd className="figure">{formatNumber(run.failed)}</dd>
          </div>
        </dl>
      </section>

      <form className="filters" method="get" action="/calidad" aria-label="Filtros de pruebas">
        <label>
          Ejecución
          <select name="run" defaultValue={run.invocation_id}>
            {runs.map((r) => (
              <option key={r.invocation_id} value={r.invocation_id}>
                {formatDateTime(r.executed_at)} · {r.failed} fallidas
              </option>
            ))}
          </select>
        </label>
        <label>
          Estado
          <select name="status" defaultValue={status ?? ""}>
            <option value="">Todos</option>
            {TEST_STATUSES.map((s) => (
              <option key={s} value={s}>
                {TEST_LABELS[s]}
              </option>
            ))}
          </select>
        </label>
        <label>
          Modelo
          <select name="model" defaultValue={model ?? ""}>
            <option value="">Todos</option>
            {tests.models.map((m) => (
              <option key={m} value={m}>
                {m}
              </option>
            ))}
          </select>
        </label>
        <button type="submit" className="button">
          Filtrar
        </button>
      </form>

      <table className="table" data-testid="tests-table">
        <caption className="visually-hidden">Resultados de pruebas de dbt</caption>
        <thead>
          <tr>
            <th scope="col">Prueba</th>
            <th scope="col">Modelo</th>
            <th scope="col">Estado</th>
            <th scope="col" className="num">
              Filas con falla
            </th>
            <th scope="col">Detalle</th>
            <th scope="col" className="num">
              Duración
            </th>
          </tr>
        </thead>
        <tbody>
          {tests.items.map((t) => (
            <tr key={`${t.model}-${t.test}`}>
              <td className="mono small">{t.test}</td>
              <td className="mono small">
                {t.model ?? "—"}
                {t.column && <span className="muted">.{t.column}</span>}
              </td>
              <td>
                <TestStatusBadge status={t.status} />
              </td>
              <td className="num">{formatNumber(t.failures)}</td>
              <td className="small">{t.status === "pass" ? "—" : (t.message ?? "—")}</td>
              <td className="num">{formatDuration(t.duration_seconds)}</td>
            </tr>
          ))}
          {tests.items.length === 0 && (
            <tr>
              <td colSpan={6} className="muted">
                Ninguna prueba coincide con los filtros.
              </td>
            </tr>
          )}
        </tbody>
      </table>
      {pages > 1 && (
        <nav className="pager" aria-label="Paginación de pruebas">
          {page > 1 && <Link href={link(page - 1)}>← Anteriores</Link>}
          <span>
            Página {page} de {pages}
          </span>
          {page < pages && <Link href={link(page + 1)}>Siguientes →</Link>}
        </nav>
      )}
    </>
  );
}

export function CalidadPage({ searchParams }: { searchParams: SearchParams }) {
  return (
    <>
      <Suspense fallback={<h1>Calidad</h1>}>
        <QualityHeader current="pruebas" />
      </Suspense>
      <Suspense fallback={<p aria-busy="true">Consultando los resultados de dbt…</p>}>
        <Tests searchParams={searchParams} />
      </Suspense>
    </>
  );
}
