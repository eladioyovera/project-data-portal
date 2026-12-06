import { Suspense, type ReactNode } from "react";

import { RoleNav, UserMenu } from "@/modules/nav";
import { AppShell } from "@/shared/layout/AppShell";

export default function PortalLayout({ children }: { children: ReactNode }) {
  return (
    <AppShell
      nav={
        <Suspense fallback={<p className="nav-loading">Cargando menú…</p>}>
          <RoleNav />
        </Suspense>
      }
      user={
        <Suspense fallback={null}>
          <UserMenu />
        </Suspense>
      }
    >
      {children}
    </AppShell>
  );
}
