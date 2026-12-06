import type { ReactNode } from "react";

/** Estructura del portal: cabecera, menú lateral y contenido. Recibe el menú y el usuario como slots. */
export function AppShell({
  nav,
  user,
  children,
}: {
  nav: ReactNode;
  user: ReactNode;
  children: ReactNode;
}) {
  return (
    <div className="shell">
      <a className="skip-link" href="#contenido">
        Saltar al contenido
      </a>
      <header className="shell__header">
        <span className="shell__brand">Portal Maestro de Datos</span>
        <span className="shell__subtitle">FONCODES</span>
        <div className="shell__user">{user}</div>
      </header>
      <nav className="shell__nav" aria-label="Módulos del portal">
        {nav}
      </nav>
      <main id="contenido" className="shell__main">
        {children}
      </main>
    </div>
  );
}
