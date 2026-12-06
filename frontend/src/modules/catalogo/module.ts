import type { ModuleDefinition } from "@/modules/types";

export const catalogoModule: ModuleDefinition = {
  id: "catalogo",
  title: "Catálogo",
  href: "/catalogo",
  description: "Catálogo, linaje y columnas sensibles de Unity Catalog",
  roles: ["admin", "data_engineer", "analyst", "auditor"],
  order: 30,
};
