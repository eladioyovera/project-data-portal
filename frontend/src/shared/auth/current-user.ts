import "server-only";

import { redirect } from "next/navigation";
import { cache } from "react";

import { BackendError, backendFetch } from "../api/backend";
import type { Role } from "./roles";

export type CurrentUser = { oid: string; name: string; email: string | null; roles: Role[] };

/**
 * Usuario actual según el backend (`GET /me`), la única fuente de roles (ADR-0015).
 * Se memoriza por petición. Sin sesión → /login; sesión rechazada → limpiar y volver a /login;
 * sin roles → /sin-acceso.
 */
export const getCurrentUser = cache(async (): Promise<CurrentUser> => {
  try {
    return await backendFetch<CurrentUser>("/me");
  } catch (error) {
    if (error instanceof BackendError) {
      if (error.status === 401) redirect("/auth/expirada");
      if (error.status === 403) redirect("/sin-acceso");
    }
    throw error;
  }
});

export function hasAnyRole(user: CurrentUser, roles: readonly Role[]): boolean {
  return roles.length === 0 || roles.some((r) => user.roles.includes(r));
}
