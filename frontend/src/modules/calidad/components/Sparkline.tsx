/** Tendencia mínima de un porcentaje (0–100) por lote. La lista de valores va en el texto
 * accesible: la línea nunca es la única forma de leer el dato (RNF-29). */
export function Sparkline({ values, label }: { values: number[]; label: string }) {
  const w = 96;
  const h = 24;
  if (values.length === 0) return <span className="muted">—</span>;
  const min = Math.min(...values, 90);
  const max = 100;
  const span = Math.max(max - min, 1);
  const step = values.length > 1 ? w / (values.length - 1) : 0;
  const points = values.map(
    (v, i) => `${(i * step).toFixed(1)},${(h - ((v - min) / span) * h).toFixed(1)}`,
  );
  const last = points.at(-1)!.split(",");
  return (
    <svg
      className="sparkline"
      viewBox={`-2 -2 ${w + 4} ${h + 4}`}
      width={w + 4}
      height={h + 4}
      role="img"
      aria-label={label}
    >
      <polyline points={points.join(" ")} fill="none" />
      <circle cx={last[0]} cy={last[1]} r="2.5" />
    </svg>
  );
}
