import { Suspense } from "react";

import { LoginPanel } from "./LoginPanel";

type Props = { searchParams: Promise<Record<string, string | string[] | undefined>> };

export function LoginPage({ searchParams }: Props) {
  return (
    <main className="login">
      <div className="login__card">
        <h1>Portal Maestro de Datos</h1>
        <p className="muted">FONCODES · Acceso con su cuenta institucional</p>
        <Suspense fallback={<p>Cargando…</p>}>
          <LoginPanel searchParams={searchParams} />
        </Suspense>
      </div>
    </main>
  );
}
