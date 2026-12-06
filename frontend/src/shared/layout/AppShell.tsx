import Link from "next/link";
import type { ReactNode } from "react";

export type NavItem = { id: string; title: string; href: string };

/** Estructura del portal: cabecera, menú lateral y contenido. */
export function AppShell({ nav, children }: { nav: readonly NavItem[]; children: ReactNode }) {
  return (
    <div className="shell">
      <a className="skip-link" href="#contenido">
        Saltar al contenido
      </a>
      <header className="shell__header">
        <span className="shell__brand">Portal Maestro de Datos</span>
        <span className="shell__subtitle">FONCODES</span>
      </header>
      <nav className="shell__nav" aria-label="Módulos del portal">
        <ul>
          {nav.map((item) => (
            <li key={item.id}>
              <Link href={item.href}>{item.title}</Link>
            </li>
          ))}
        </ul>
      </nav>
      <main id="contenido" className="shell__main">
        {children}
      </main>
    </div>
  );
}
