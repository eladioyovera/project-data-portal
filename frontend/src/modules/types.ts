import type { Role } from "@/shared/auth/roles";

/** Definición de un módulo del frontend para el registro y la navegación (ADR-0011). */
export type ModuleDefinition = {
  id: string;
  title: string;
  href: string;
  description: string;
  /** Roles que ven el módulo. Vacío = todos los usuarios autenticados. */
  roles: readonly Role[];
  /** Orden en el menú. */
  order: number;
};
