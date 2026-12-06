import { Suspense, type ReactNode } from "react";

import { getCurrentUser, hasAnyRole } from "@/shared/auth/current-user";
import type { Role } from "@/shared/auth/roles";
import { Forbidden } from "@/shared/ui/Forbidden";

import type { ModuleDefinition } from "./types";

type GateProps = { roles: readonly Role[]; title: string; children: ReactNode };

async function Gate({ roles, title, children }: GateProps) {
  const user = await getCurrentUser();
  return hasAnyRole(user, roles) ? children : <Forbidden title={title} />;
}

/** Muestra el contenido solo a los roles indicados (RF-02). La sesión se lee tras <Suspense>. */
export function RoleGate(props: GateProps) {
  return (
    <Suspense fallback={<p aria-busy="true">Cargando…</p>}>
      <Gate {...props} />
    </Suspense>
  );
}

export function ModuleGate({
  module,
  children,
}: {
  module: ModuleDefinition;
  children: ReactNode;
}) {
  return (
    <RoleGate roles={module.roles} title={module.title}>
      {children}
    </RoleGate>
  );
}
