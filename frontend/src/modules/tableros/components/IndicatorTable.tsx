import { formatNumber } from "@/shared/ui/format";

import type { Indicator } from "../types";

const VALUE = new Intl.NumberFormat("es-PE", { maximumFractionDigits: 2 });

/** RF-20: cada indicador con fórmula, fuente y periodicidad, y su valor por portafolio. */
export function IndicatorTable({
  indicators,
  testId,
}: {
  indicators: Indicator[];
  testId?: string;
}) {
  const portfolios = [
    ...new Set(indicators.flatMap((i) => i.valores.map((v) => v.portafolio))),
  ].toSorted();
  return (
    <div className="table-scroll" role="region" aria-label="Indicadores" tabIndex={0}>
      <table className="table" data-testid={testId}>
        <thead>
          <tr>
            <th scope="col">Indicador</th>
            <th scope="col">Fórmula</th>
            <th scope="col">Fuente</th>
            <th scope="col">Periodicidad</th>
            {portfolios.map((p) => (
              <th key={p} scope="col" className="num">
                {p}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {indicators.map((i) => {
            const byPortfolio = new Map(i.valores.map((v) => [v.portafolio, v]));
            return (
              <tr key={i.codigo} data-testid={`indicador-${i.codigo}`}>
                <th scope="row">
                  <span className="mono small muted">{i.codigo}</span> {i.nombre}
                  <span className="muted small"> · {i.responsable}</span>
                </th>
                <td className="small">{i.formula}</td>
                <td className="mono small">{i.fuente}</td>
                <td className="small">{i.periodicidad}</td>
                {portfolios.map((p) => {
                  const v = byPortfolio.get(p);
                  const detail =
                    v?.numerador != null && v.denominador != null
                      ? `${formatNumber(v.numerador)} / ${formatNumber(v.denominador)}`
                      : v?.emprendimientos != null
                        ? `${v.emprendimientos} emprendimientos`
                        : undefined;
                  return (
                    <td key={p} className="num" title={detail}>
                      {v?.valor == null ? "—" : `${VALUE.format(v.valor)} ${i.unidad}`}
                    </td>
                  );
                })}
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
