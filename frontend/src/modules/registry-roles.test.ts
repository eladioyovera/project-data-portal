/**
 * Criterio de terminado de la fase 1: cada rol ve únicamente sus módulos (RF-02).
 * Las reglas replican los permisos de la API (doc 06 §3).
 */
import { describe, expect, it } from "vitest";

import type { Role } from "@/shared/auth/roles";

import { modulesForRoles } from "./registry";

const EXPECTED: Record<Role, string[]> = {
  admin: ["inicio", "pipelines", "calidad", "catalogo", "tableros", "auditoria", "administracion"],
  data_engineer: ["inicio", "pipelines", "calidad", "catalogo", "tableros"],
  analyst: ["inicio", "pipelines", "calidad", "catalogo", "tableros"],
  viewer: ["inicio", "tableros"],
  auditor: ["inicio", "catalogo", "tableros", "auditoria"],
};

describe("módulos visibles por rol", () => {
  it.each(Object.entries(EXPECTED))("%s", (role, modules) => {
    expect(modulesForRoles([role as Role]).map((m) => m.id)).toEqual(modules);
  });
});
