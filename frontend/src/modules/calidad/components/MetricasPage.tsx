import { Suspense } from "react";

import { formatDateTime, formatNumber } from "@/shared/ui/format";

import { getMetrics } from "../api";
import { qualityErrorMessage } from "./QualityError";
import { QualityHeader } from "./QualityHeader";
import { Sparkline } from "./Sparkline";

const PCT = new Intl.NumberFormat("es-PE", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const pct = (v: number) => `${PCT.format(v)} %`;

/** RF-10: métricas por tabla en el último lote y tendencia de completitud por lote (S-24). */
async function Metrics() {
  let metrics;
  try {
    metrics = await getMetrics();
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
  return (
    <table className="table" data-testid="metrics-table">
      <caption className="visually-hidden">Métricas de calidad por tabla, último lote</caption>
      <thead>
        <tr>
          <th scope="col">Tabla</th>
          <th scope="col">Último lote</th>
          <th scope="col" className="num">
            Filas
          </th>
          <th scope="col" className="num">
            Completitud
          </th>
          <th scope="col" className="num">
            Duplicados
          </th>
          <th scope="col" className="num">
            Nulos
          </th>
          <th scope="col" className="num">
            Fuera de rango
          </th>
          <th scope="col">Completitud por lote</th>
        </tr>
      </thead>
      <tbody>
        {metrics.map((m) => (
          <tr key={m.table}>
            <td>
              <span className="mono small">{m.table}</span>
              <span className="tag">{m.source}</span>
            </td>
            <td className="figure small">{formatDateTime(m.latest.ingest_ts)}</td>
            <td className="num">{formatNumber(m.latest.rows)}</td>
            <td className="num">{pct(m.latest.pct_completeness)}</td>
            <td className="num">{pct(m.latest.pct_duplicates)}</td>
            <td className="num">{pct(m.latest.pct_nulls)}</td>
            <td className="num">{pct(m.latest.pct_out_of_range)}</td>
            <td>
              <Sparkline
                values={m.trend.map((t) => t.pct_completeness)}
                label={`Completitud de ${m.table} en los últimos ${m.trend.length} lotes: ${m.trend
                  .map((t) => pct(t.pct_completeness))
                  .join(", ")}`}
              />
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

export function MetricasPage() {
  return (
    <>
      <Suspense fallback={<h1>Calidad</h1>}>
        <QualityHeader current="metricas" />
      </Suspense>
      <Suspense fallback={<p aria-busy="true">Consultando las métricas…</p>}>
        <Metrics />
      </Suspense>
    </>
  );
}
