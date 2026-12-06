import { getCurrentUser } from "@/shared/auth/current-user";
import { ROLE_LABELS } from "@/shared/auth/roles";
import { NavLinks } from "@/shared/layout/NavLinks";

import { modulesForRoles } from "./registry";

/** Menú del portal filtrado por los roles del usuario actual (RF-02). */
export async function RoleNav() {
  const user = await getCurrentUser();
  const items = modulesForRoles(user.roles).map(({ id, title, href }) => ({ id, title, href }));
  return <NavLinks items={items} />;
}

/** Nombre, roles y cierre de sesión del usuario actual. */
export async function UserMenu() {
  const user = await getCurrentUser();
  return (
    <div className="user-menu">
      <span className="user-menu__name" data-testid="user-name">
        {user.name}
      </span>
      <span className="user-menu__roles">{user.roles.map((r) => ROLE_LABELS[r]).join(", ")}</span>
      <form action="/auth/logout" method="post">
        <button type="submit" className="link-button">
          Cerrar sesión
        </button>
      </form>
    </div>
  );
}
