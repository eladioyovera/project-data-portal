import { describe, expect, it } from "vitest";

import { modulesForRoles } from "./registry";
import type { ModuleDefinition } from "./types";

const def = (id: string, roles: ModuleDefinition["roles"], order: number): ModuleDefinition => ({
  id,
  title: id,
  href: `/${id}`,
  description: "",
  roles,
  order,
});

describe("modulesForRoles (RF-02)", () => {
  const modules = [
    def("auditoria", ["auditor", "admin"], 3),
    def("inicio", [], 0),
    def("pipelines", ["admin", "data_engineer", "analyst"], 1),
  ];

  it("muestra solo los módulos permitidos para el rol, en orden", () => {
    expect(modulesForRoles(["viewer"], modules).map((m) => m.id)).toEqual(["inicio"]);
    expect(modulesForRoles(["auditor"], modules).map((m) => m.id)).toEqual(["inicio", "auditoria"]);
    expect(modulesForRoles(["admin"], modules).map((m) => m.id)).toEqual([
      "inicio",
      "pipelines",
      "auditoria",
    ]);
  });

  it("sin roles solo ve módulos abiertos a todos", () => {
    expect(modulesForRoles([], modules).map((m) => m.id)).toEqual(["inicio"]);
  });
});
