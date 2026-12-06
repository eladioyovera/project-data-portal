import type { Role } from "@/shared/auth/roles";

import { administracionModule } from "@/modules/administracion";
import { auditoriaModule } from "@/modules/auditoria";
import { calidadModule } from "@/modules/calidad";
import { catalogoModule } from "@/modules/catalogo";
import { inicioModule } from "@/modules/inicio";
import { pipelinesModule } from "@/modules/pipelines";
import { tablerosModule } from "@/modules/tableros";
import type { ModuleDefinition } from "./types";

/**
 * Registro de módulos del frontend. Agregar un módulo = crear `src/modules/<id>/`,
 * exportar su definición en su `index.ts` y añadirla aquí. Nada más cambia.
 * Los roles replican los del backend (doc 06); el backend es quien los hace cumplir.
 */
export const MODULES: readonly ModuleDefinition[] = [
  inicioModule,
  pipelinesModule,
  calidadModule,
  catalogoModule,
  tablerosModule,
  auditoriaModule,
  administracionModule,
];

/** Módulos visibles para un conjunto de roles, en orden de menú (RF-02). */
export function modulesForRoles(
  roles: readonly Role[],
  modules: readonly ModuleDefinition[] = MODULES,
): ModuleDefinition[] {
  return modules
    .filter((m) => m.roles.length === 0 || m.roles.some((r) => roles.includes(r)))
    .toSorted((a, b) => a.order - b.order);
}
