import type { ModuleDefinition } from "@/modules/types";

export const administracionModule: ModuleDefinition = {
  id: "administracion",
  title: "Administración",
  href: "/administracion",
  description: "Conexiones a las plataformas y carga manual de archivos",
  roles: ["admin"],
  order: 60,
};
