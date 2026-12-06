import type { ModuleDefinition } from "@/modules/types";

export const pipelinesModule: ModuleDefinition = {
  id: "pipelines",
  title: "Pipelines",
  href: "/pipelines",
  description: "Estado, historial y ejecución de los pipelines de ingesta",
  roles: ["admin", "data_engineer", "analyst"],
  order: 10,
};
