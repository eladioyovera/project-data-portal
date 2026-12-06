import type { Metadata } from "next";

import { modulesForRoles } from "@/modules/registry";
import { ROLES } from "@/shared/auth/roles";
import { AppShell } from "@/shared/layout/AppShell";

import "./globals.css";

export const metadata: Metadata = {
  title: "Portal Maestro de Datos — FONCODES",
  description: "Capa de control sobre las plataformas de datos de FONCODES",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  // Fase 0: sin sesión todavía; el menú se filtrará por los roles del usuario en la fase 1.
  const nav = modulesForRoles(ROLES);
  return (
    <html lang="es">
      <body>
        <AppShell nav={nav}>{children}</AppShell>
      </body>
    </html>
  );
}
