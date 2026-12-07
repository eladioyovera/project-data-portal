/**
 * Gráficos de la vista de demostración (RF-18, RF-19). SVG del servidor, sin JavaScript:
 * - Niveles de avance: rampa ordinal de cobre de un solo tono (validada contra la superficie
 *   oscura); cada marca lleva su etiqueta y cada gráfico tiene su tabla equivalente.
 * - Una sola serie: un solo color neutro.
 * - Pasar el puntero sobre una marca muestra su valor (<title>).
 */
import { formatNumber } from "@/shared/ui/format";

import { formatMonth, NIVELES, type Count } from "../types";

const NIVEL_CLASS: Record<string, string> = {
  Inicial: "nivel-1",
  "En desarrollo": "nivel-2",
  Consolidado: "nivel-3",
};

/** Leyenda de niveles. Con `counts`, cada nivel lleva su valor y porcentaje en color de texto
 * (no dentro de la barra: el texto sobre el cobre medio no alcanza el contraste AA). */
export function NivelLegend({ counts, total }: { counts?: Count[]; total?: number } = {}) {
  const byLabel = new Map(counts?.map((c) => [c.label, c.value]));
  return (
    <ul className="legend" aria-label="Niveles de avance">
      {NIVELES.map((n) => {
        const v = byLabel.get(n);
        return (
          <li key={n}>
            <span className={`legend__swatch ${NIVEL_CLASS[n]}`} aria-hidden="true" />
            {n}
            {v !== undefined && total ? (
              <span className="figure">
                {formatNumber(v)} ({((v / total) * 100).toFixed(0)} %)
              </span>
            ) : null}
          </li>
        );
      })}
    </ul>
  );
}

/** Barra apilada única de 100 %: composición del total por nivel, con etiquetas directas. */
export function NivelStack({ counts, total }: { counts: Count[]; total: number }) {
  if (total === 0) return <p className="muted">Sin emprendimientos para estos filtros.</p>;
  return (
    <div
      className="stack"
      role="img"
      aria-label={counts.map((c) => `${c.label}: ${c.value}`).join(", ")}
    >
      {counts.map((c) => {
        const pct = (c.value / total) * 100;
        return (
          <div
            key={c.label}
            className={`stack__segment ${NIVEL_CLASS[c.label] ?? ""}`}
            style={{ flexGrow: c.value }}
            title={`${c.label}: ${formatNumber(c.value)} (${pct.toFixed(0)} %)`}
          ></div>
        );
      })}
    </div>
  );
}

/** Barras horizontales de una sola serie, ordenadas de mayor a menor, con su valor. */
export function BarList({ counts, label }: { counts: Count[]; label: string }) {
  const max = Math.max(1, ...counts.map((c) => c.value));
  return (
    <table className="barlist">
      <caption className="visually-hidden">{label}</caption>
      <tbody>
        {counts.map((c) => (
          <tr key={c.label}>
            <th scope="row">{c.label}</th>
            <td>
              <span
                className="barlist__bar"
                style={{ width: `${(c.value / max) * 100}%` }}
                aria-hidden="true"
              />
            </td>
            <td className="num">{formatNumber(c.value)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

type MonthPoint = { anio_mes: number; nivel: string; value: number };

/** Evolución mensual: áreas apiladas por nivel (el total se lee arriba). Un eje, en emprendimientos. */
export function EvolutionChart({ points }: { points: MonthPoint[] }) {
  const months = [...new Set(points.map((p) => p.anio_mes))].toSorted((a, b) => a - b);
  if (months.length < 2)
    return <p className="muted">Se necesitan al menos dos meses para ver la evolución.</p>;
  const value = new Map(points.map((p) => [`${p.anio_mes}|${p.nivel}`, p.value]));
  const totals = months.map((m) => NIVELES.reduce((s, n) => s + (value.get(`${m}|${n}`) ?? 0), 0));
  const W = 720;
  const H = 220;
  const pad = { l: 44, r: 12, t: 10, b: 26 };
  const max = Math.max(1, ...totals);
  const niceMax =
    Math.ceil(max / 10 ** Math.floor(Math.log10(max))) * 10 ** Math.floor(Math.log10(max));
  const x = (i: number) => pad.l + (i / (months.length - 1)) * (W - pad.l - pad.r);
  const y = (v: number) => H - pad.b - (v / niceMax) * (H - pad.t - pad.b);

  const base = months.map(() => 0);
  const areas = NIVELES.map((n) => {
    const lower = [...base];
    months.forEach((m, i) => (base[i] += value.get(`${m}|${n}`) ?? 0));
    const top = months.map((_, i) => `${x(i).toFixed(1)},${y(base[i]).toFixed(1)}`);
    const bottom = months.map((_, i) => `${x(i).toFixed(1)},${y(lower[i]).toFixed(1)}`).reverse();
    return { n, d: `M${top.join(" L")} L${bottom.join(" L")} Z` };
  });
  const ticks = [0, niceMax / 2, niceMax];
  const yearStarts = months.map((m, i) => ({ m, i })).filter(({ m }) => m % 100 === 1);
  const step = (W - pad.l - pad.r) / (months.length - 1);

  return (
    <svg
      className="evolution"
      viewBox={`0 0 ${W} ${H}`}
      role="img"
      aria-label={`Emprendimientos por nivel de avance, de ${formatMonth(months[0])} a ${formatMonth(months.at(-1))}. Detalle en la tabla.`}
    >
      {ticks.map((t) => (
        <g key={t}>
          <line className="evolution__grid" x1={pad.l} x2={W - pad.r} y1={y(t)} y2={y(t)} />
          <text className="evolution__tick" x={pad.l - 6} y={y(t) + 4} textAnchor="end">
            {formatNumber(t)}
          </text>
        </g>
      ))}
      {areas.map((a) => (
        <path key={a.n} className={`evolution__area ${NIVEL_CLASS[a.n]}`} d={a.d} />
      ))}
      {yearStarts.map(({ m, i }) => (
        <text key={m} className="evolution__tick" x={x(i)} y={H - 8} textAnchor="middle">
          {Math.floor(m / 100)}
        </text>
      ))}
      {months.map((m, i) => (
        <rect
          key={m}
          className="evolution__hit"
          x={x(i) - step / 2}
          y={pad.t}
          width={step}
          height={H - pad.t - pad.b}
        >
          <title>
            {`${formatMonth(m)} · total ${formatNumber(totals[i])}\n${NIVELES.map((n) => `${n}: ${formatNumber(value.get(`${m}|${n}`) ?? 0)}`).join("\n")}`}
          </title>
        </rect>
      ))}
    </svg>
  );
}

/** Cambio porcentual por variable entre línea base y salida. Cada variable tiene su unidad,
 * así que solo el cambio relativo comparte eje (nunca dos escalas en un gráfico). */
export function ChangeBars({ rows }: { rows: { label: string; value: number | null }[] }) {
  const max = Math.max(1, ...rows.map((r) => Math.abs(r.value ?? 0)));
  const hasNegative = rows.some((r) => (r.value ?? 0) < 0);
  return (
    <table className={`barlist${hasNegative ? " barlist--diverging" : ""}`}>
      <caption className="visually-hidden">Cambio porcentual entre línea base y salida</caption>
      <tbody>
        {rows.map((r) => {
          const v = r.value ?? 0;
          const w = (Math.abs(v) / max) * (hasNegative ? 50 : 100);
          return (
            <tr key={r.label}>
              <th scope="row">{r.label}</th>
              <td>
                <span
                  className={`barlist__bar${v < 0 ? " barlist__bar--negative" : ""}`}
                  style={
                    hasNegative
                      ? { width: `${w}%`, marginLeft: v < 0 ? `${50 - w}%` : "50%" }
                      : { width: `${w}%` }
                  }
                  aria-hidden="true"
                />
              </td>
              <td className="num">
                {r.value === null
                  ? "—"
                  : `${v > 0 ? "+" : v < 0 ? "−" : ""}${Math.abs(v).toFixed(1)} %`}
              </td>
            </tr>
          );
        })}
      </tbody>
    </table>
  );
}
