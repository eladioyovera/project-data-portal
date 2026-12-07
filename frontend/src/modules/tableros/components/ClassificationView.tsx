import { formatNumber } from "@/shared/ui/format";

import { formatMonth, NIVELES, type ClassificationDemo } from "../types";
import { BarList, EvolutionChart, NivelLegend, NivelStack } from "./charts";

/** RF-18: estado al último mes del periodo y evolución mensual por nivel de avance (S-33). */
export function ClassificationView({ data }: { data: ClassificationDemo }) {
  const months = [...new Set(data.evolucion.map((e) => e.anio_mes))]
    .toSorted((a, b) => b - a)
    .slice(0, 12);
  const cell = new Map(data.evolucion.map((e) => [`${e.anio_mes}|${e.nivel}`, e.value]));
  const lineas = [...new Set(data.linea_por_nivel.map((c) => c.linea))].toSorted();
  const cross = new Map(data.linea_por_nivel.map((c) => [`${c.linea}|${c.nivel}`, c.value]));
  return (
    <>
      <section className="card" aria-labelledby="estado-titulo">
        <p className="kicker">Estado a {formatMonth(data.corte)}</p>
        <h2 id="estado-titulo" className="visually-hidden">
          Estado actual
        </h2>
        <p className="hero" data-testid="total-emprendimientos">
          <span className="figure">{formatNumber(data.total)}</span> emprendimientos
        </p>
        <NivelStack counts={data.por_nivel} total={data.total} />
        <NivelLegend counts={data.por_nivel} total={data.total} />
      </section>

      <div className="grid-2">
        <section className="card" aria-labelledby="linea-titulo">
          <h2 id="linea-titulo">Por línea</h2>
          <BarList counts={data.por_linea} label="Emprendimientos por línea" />
        </section>
        <section className="card" aria-labelledby="tipo-titulo">
          <h2 id="tipo-titulo">Por tipo</h2>
          <BarList counts={data.por_tipo} label="Emprendimientos por tipo" />
        </section>
      </div>

      <section className="card" aria-labelledby="evolucion-titulo">
        <h2 id="evolucion-titulo">Evolución por nivel de avance</h2>
        <NivelLegend />
        <EvolutionChart points={data.evolucion} />
        <details>
          <summary>Ver los últimos 12 meses en tabla</summary>
          <table className="table">
            <thead>
              <tr>
                <th scope="col">Mes</th>
                {NIVELES.map((n) => (
                  <th key={n} scope="col" className="num">
                    {n}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {months.map((m) => (
                <tr key={m}>
                  <td>{formatMonth(m)}</td>
                  {NIVELES.map((n) => (
                    <td key={n} className="num">
                      {formatNumber(cell.get(`${m}|${n}`) ?? 0)}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </details>
      </section>

      <section className="card" aria-labelledby="cruce-titulo">
        <h2 id="cruce-titulo">Línea por nivel de avance, a {formatMonth(data.corte)}</h2>
        <table className="table" data-testid="cross-table">
          <thead>
            <tr>
              <th scope="col">Línea</th>
              {NIVELES.map((n) => (
                <th key={n} scope="col" className="num">
                  {n}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {lineas.map((l) => (
              <tr key={l}>
                <th scope="row">{l}</th>
                {NIVELES.map((n) => (
                  <td key={n} className="num">
                    {formatNumber(cross.get(`${l}|${n}`) ?? 0)}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </>
  );
}
