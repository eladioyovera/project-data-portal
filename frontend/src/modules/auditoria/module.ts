import type { ModuleDefinition } from "@/modules/types";

export const auditoriaModule: ModuleDefinition = {
  id: "auditoria",
  title: "Auditoría",
  href: "/auditoria",
  description: "Registro de accesos y acciones sobre datos sensibles",
  roles: ["auditor", "admin"],
  order: 50,
};
