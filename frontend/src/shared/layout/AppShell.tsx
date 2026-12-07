import Link from "next/link";
import type { ReactNode } from "react";

import { BrandLockup, PRODUCT_CREDIT } from "../brand";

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
        <Link href="/" className="shell__brand">
          <BrandLockup />
        </Link>
        <span className="shell__context">FONCODES</span>
        <div className="shell__user">{user}</div>
      </header>
      <nav className="shell__nav" aria-label="Módulos del portal">
        {nav}
        <p className="shell__footer">{PRODUCT_CREDIT}</p>
      </nav>
      <main id="contenido" className="shell__main">
        {children}
      </main>
    </div>
  );
}
