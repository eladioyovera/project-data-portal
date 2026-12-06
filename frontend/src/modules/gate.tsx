import { Suspense, type ReactNode } from "react";

import { getCurrentUser, hasAnyRole } from "@/shared/auth/current-user";
import { Forbidden } from "@/shared/ui/Forbidden";

import type { ModuleDefinition } from "./types";

async function Gate({ module, children }: { module: ModuleDefinition; children: ReactNode }) {
  const user = await getCurrentUser();
  return hasAnyRole(user, module.roles) ? children : <Forbidden title={module.title} />;
}

/** Muestra el módulo solo a los roles permitidos (RF-02). La sesión se lee tras <Suspense>. */
export function ModuleGate({
  module,
  children,
}: {
  module: ModuleDefinition;
  children: ReactNode;
}) {
  return (
    <Suspense fallback={<p aria-busy="true">Cargando…</p>}>
      <Gate module={module}>{children}</Gate>
    </Suspense>
  );
}
