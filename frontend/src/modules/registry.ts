import type { Role } from "@/shared/auth/roles";

import { inicioModule } from "@/modules/inicio";
import type { ModuleDefinition } from "./types";

/**
 * Registro de módulos del frontend. Agregar un módulo = crear `src/modules/<id>/`,
 * exportar su definición en su `index.ts` y añadirla aquí. Nada más cambia.
 */
export const MODULES: readonly ModuleDefinition[] = [inicioModule];

/** Módulos visibles para un conjunto de roles, en orden de menú (RF-02). */
export function modulesForRoles(
  roles: readonly Role[],
  modules: readonly ModuleDefinition[] = MODULES,
): ModuleDefinition[] {
  return modules
    .filter((m) => m.roles.length === 0 || m.roles.some((r) => roles.includes(r)))
    .toSorted((a, b) => a.order - b.order);
}
