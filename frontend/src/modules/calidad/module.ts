import type { ModuleDefinition } from "@/modules/types";

export const calidadModule: ModuleDefinition = {
  id: "calidad",
  title: "Calidad",
  href: "/calidad",
  description: "Resultados de tests de dbt, métricas de calidad y duplicados",
  roles: ["admin", "data_engineer", "analyst"],
  order: 20,
};
