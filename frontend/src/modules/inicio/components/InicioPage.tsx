import { Suspense } from "react";

import { HealthPanel, HealthPanelSkeleton } from "@/modules/salud";
import { getCurrentUser } from "@/shared/auth/current-user";

async function Greeting() {
  const user = await getCurrentUser();
  return <h1>Hola, {user.name}</h1>;
}

export function InicioPage() {
  return (
    <>
      <Suspense fallback={<h1>Inicio</h1>}>
        <Greeting />
      </Suspense>
      <p className="lead">
        Capa de control sobre la ingesta, la calidad, el catálogo y los tableros de los datos de
        FONCODES.
      </p>
      {/* Datos por petición: con cacheComponents van dentro de <Suspense>. */}
      <Suspense fallback={<HealthPanelSkeleton />}>
        <HealthPanel />
      </Suspense>
    </>
  );
}
