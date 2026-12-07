import { Suspense } from "react";

import { BrandLockup, PRODUCT_CREDIT, PRODUCT_TAGLINE } from "@/shared/brand";

import { LoginPanel } from "./LoginPanel";

type Props = { searchParams: Promise<Record<string, string | string[] | undefined>> };

export function LoginPage({ searchParams }: Props) {
  return (
    <main className="login">
      <div className="login__card">
        <BrandLockup size="large" />
        <p className="kicker">{PRODUCT_TAGLINE} · FONCODES</p>
        <h1>Iniciar sesión</h1>
        <p className="muted">Acceda con su cuenta institucional.</p>
        <Suspense fallback={<p>Cargando…</p>}>
          <LoginPanel searchParams={searchParams} />
        </Suspense>
        <p className="login__footer">{PRODUCT_CREDIT}</p>
      </div>
    </main>
  );
}
