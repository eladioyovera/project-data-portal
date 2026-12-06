export type Tone = "ok" | "warning" | "error" | "unknown";

const LABELS: Record<Tone, string> = {
  ok: "Correcto",
  warning: "Advertencia",
  error: "Error",
  unknown: "Sin datos",
};

/** Semáforo accesible: el estado se comunica con texto, no solo con color (RNF-29). */
export function StatusBadge({ tone, label }: { tone: Tone; label?: string }) {
  return (
    <span className={`badge badge--${tone}`}>
      <span className="badge__dot" aria-hidden="true" />
      {label ?? LABELS[tone]}
    </span>
  );
}
