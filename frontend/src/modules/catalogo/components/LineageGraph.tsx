import Link from "next/link";

import { tableHref, type Lineage } from "../types";

const COL = 270;
const NODE_W = 236;
const NODE_H = 40;
const ROW = 54;

/** RF-14: grafo de izquierda (origen) a derecha (destino). Las listas de abajo dan el mismo
 * contenido en texto, para lectores de pantalla y teclado (RNF-29). */
export function LineageGraph({ lineage }: { lineage: Lineage }) {
  const levels = [...new Set(lineage.nodes.map((n) => n.level))].toSorted((a, b) => a - b);
  const minLevel = levels[0] ?? 0;
  const pos = new Map<string, { x: number; y: number }>();
  let maxRows = 1;
  for (const level of levels) {
    const column = lineage.nodes.filter((n) => n.level === level);
    maxRows = Math.max(maxRows, column.length);
    column.forEach((n, i) => pos.set(n.full_name, { x: (level - minLevel) * COL, y: i * ROW }));
  }
  const width = (levels.length - 1) * COL + NODE_W;
  const height = (maxRows - 1) * ROW + NODE_H;

  const upstream = lineage.nodes.filter((n) => n.level < 0);
  const downstream = lineage.nodes.filter((n) => n.level > 0);

  return (
    <>
      {/* Región desplazable: enfocable para moverse con el teclado (WCAG 2.1.1). */}
      <div
        className="lineage"
        data-testid="lineage-graph"
        role="region"
        aria-label="Grafo de linaje; el detalle en texto está debajo"
        tabIndex={0}
      >
        <svg
          viewBox={`-4 -4 ${width + 8} ${height + 8}`}
          width={width + 8}
          height={height + 8}
          aria-hidden="true"
        >
          {lineage.edges.map((e) => {
            const s = pos.get(e.source);
            const t = pos.get(e.target);
            if (!s || !t) return null;
            const x1 = s.x + NODE_W;
            const y1 = s.y + NODE_H / 2;
            const x2 = t.x;
            const y2 = t.y + NODE_H / 2;
            const mid = (x1 + x2) / 2;
            return (
              <path
                key={`${e.source}>${e.target}`}
                className="lineage__edge"
                d={`M${x1},${y1} C${mid},${y1} ${mid},${y2} ${x2},${y2}`}
              />
            );
          })}
          {lineage.nodes.map((n) => {
            const p = pos.get(n.full_name)!;
            const current = n.full_name === lineage.table;
            return (
              <g key={n.full_name} transform={`translate(${p.x},${p.y})`}>
                <rect
                  className={`lineage__node lineage__node--${n.schema_name}${current ? " lineage__node--current" : ""}`}
                  width={NODE_W}
                  height={NODE_H}
                  rx="6"
                />
                <text className="lineage__schema" x="10" y="15">
                  {n.schema_name}
                </text>
                <text className="lineage__name" x="10" y="31">
                  {n.name.length > 34 ? `${n.name.slice(0, 33)}…` : n.name}
                </text>
              </g>
            );
          })}
        </svg>
      </div>
      <div className="lineage-lists">
        <section aria-labelledby="aguas-arriba">
          <h3 id="aguas-arriba">Aguas arriba ({upstream.length})</h3>
          {upstream.length === 0 ? (
            <p className="muted small">Es una fuente: no depende de otras tablas.</p>
          ) : (
            <ul>
              {upstream.map((n) => (
                <li key={n.full_name}>
                  <Link href={tableHref(n.full_name)} className="mono small">
                    {n.schema_name}.{n.name}
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </section>
        <section aria-labelledby="aguas-abajo">
          <h3 id="aguas-abajo">Aguas abajo ({downstream.length})</h3>
          {downstream.length === 0 ? (
            <p className="muted small">Nada depende de esta tabla.</p>
          ) : (
            <ul>
              {downstream.map((n) => (
                <li key={n.full_name}>
                  <Link href={tableHref(n.full_name)} className="mono small">
                    {n.schema_name}.{n.name}
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>
    </>
  );
}
