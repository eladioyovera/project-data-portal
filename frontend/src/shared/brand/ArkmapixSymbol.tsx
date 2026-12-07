/**
 * Símbolo ARKMAPIX, versión negativa para el registro oscuro (manual §02): asta y trayectoria
 * en hueso, nodo en cobre claro. Por debajo de 24 px el manual elimina la trayectoria.
 * Reconstrucción geométrica del manual (S-22).
 */
export function ArkmapixSymbol({ size = 28, title }: { size?: number; title?: string }) {
  const small = size < 24;
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 64 64"
      role={title ? "img" : undefined}
      aria-label={title}
      aria-hidden={title ? undefined : true}
      focusable="false"
    >
      <path
        d="M15 54 L32 12 L49 54"
        fill="none"
        stroke="var(--hueso)"
        strokeWidth={small ? 10 : 9}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      {!small && (
        <path
          d="M8 53 C24 44 40 34 50 38.5"
          fill="none"
          stroke="var(--hueso)"
          strokeWidth={4.5}
          strokeLinecap="round"
        />
      )}
      <circle cx="52" cy="38.5" r={small ? 6 : 5} fill="var(--cobre-light)" />
    </svg>
  );
}
