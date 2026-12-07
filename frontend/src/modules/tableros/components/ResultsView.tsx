import { formatNumber } from "@/shared/ui/format";

import type { ResultsDemo } from "../types";
import { ChangeBars } from "./charts";
import { IndicatorTable } from "./IndicatorTable";

const NUM = new Intl.NumberFormat("es-PE", { maximumFractionDigits: 2 });

/** RF-19: línea base vs. salida por variable, solo con pares válidos. */
export function ResultsView({ data }: { data: ResultsDemo }) {
  const multi = new Set(data.variables.map((v) => v.portafolio)).size > 1;
  const label = (v: ResultsDemo["variables"][number]) =>
    multi ? `${v.variable_nombre} (${v.portafolio})` : v.variable_nombre;
  return (
    <>
      <section className="card" aria-labelledby="cambio-titulo">
        <h2 id="cambio-titulo">Cambio entre línea base y salida</h2>
        <p className="muted small">
          Cambio porcentual del promedio por variable. Cada variable tiene su unidad: los valores
          absolutos están en la tabla.
        </p>
        <ChangeBars
          rows={data.variables.map((v) => ({ label: label(v), value: v.cambio_porcentual }))}
        />
      </section>

      <section className="card" aria-labelledby="variables-titulo">
        <h2 id="variables-titulo">Variables clave</h2>
        <table className="table" data-testid="variables-table">
          <thead>
            <tr>
              <th scope="col">Variable</th>
              <th scope="col">Unidad</th>
              <th scope="col" className="num">
                Emprendimientos
              </th>
              <th scope="col" className="num">
                Línea base
              </th>
              <th scope="col" className="num">
                Salida
              </th>
              <th scope="col" className="num">
                Cambio
              </th>
            </tr>
          </thead>
          <tbody>
            {data.variables.map((v) => (
              <tr key={`${v.portafolio}-${v.variable_codigo}`}>
                <th scope="row">{label(v)}</th>
                <td className="small">{v.unidad}</td>
                <td className="num">{formatNumber(v.emprendimientos)}</td>
                <td className="num">{NUM.format(v.promedio_base)}</td>
                <td className="num">{NUM.format(v.promedio_salida)}</td>
                <td className="num">
                  {v.cambio_absoluto > 0 ? "+" : ""}
                  {NUM.format(v.cambio_absoluto)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <section className="card" aria-labelledby="ir-titulo">
        <h2 id="ir-titulo">Indicadores de resultado</h2>
        <IndicatorTable indicators={data.indicadores} />
      </section>
    </>
  );
}
