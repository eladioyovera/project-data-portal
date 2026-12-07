export type Tone = "ok" | "warning" | "error" | "unknown";

const LABELS: Record<Tone, string> = {
  ok: "Correcto",
  warning: "Advertencia",
  error: "Error",
  unknown: "Sin datos",
};

/** Forma por estado: el color nunca es la única señal (manual ARKMAPIX §04, RNF-29). */
function Shape({ tone }: { tone: Tone }) {
  const common = { className: "badge__shape", viewBox: "0 0 10 10", "aria-hidden": true } as const;
  switch (tone) {
    case "ok":
      return (
        <svg {...common}>
          <circle cx="5" cy="5" r="4.5" />
        </svg>
      );
    case "warning":
      return (
        <svg {...common}>
          <path d="M5 0.5 L9.6 9.3 L0.4 9.3 Z" />
        </svg>
      );
    case "error":
      return (
        <svg {...common}>
          <rect x="1" y="1" width="8" height="8" />
        </svg>
      );
    default:
      return (
        <svg {...common}>
          <circle cx="5" cy="5" r="3.8" fill="none" strokeWidth="1.4" />
        </svg>
      );
  }
}

/** Semáforo accesible: texto, forma y color (ADR-0018, S-21). */
export function StatusBadge({ tone, label }: { tone: Tone; label?: string }) {
  return (
    <span className={`badge badge--${tone}`} data-tone={tone}>
      <Shape tone={tone} />
      {label ?? LABELS[tone]}
    </span>
  );
}
