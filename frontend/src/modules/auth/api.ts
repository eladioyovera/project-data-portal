import "server-only";

import { backendFetch } from "@/shared/api/backend";
import type { Role } from "@/shared/auth/roles";

export type MockUser = { id: string; name: string; roles: Role[] };

/** Usuarios de prueba (solo AUTH_MODE=mock). Endpoint público del backend. */
export function getMockUsers(): Promise<MockUser[]> {
  return backendFetch<MockUser[]>("/auth/mock-users", { auth: false });
}
