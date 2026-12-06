import { Suspense } from "react";

import { HealthPanel, HealthPanelSkeleton } from "@/modules/salud";

export function InicioPage() {
  return (
    <>
      <h1>Inicio</h1>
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
