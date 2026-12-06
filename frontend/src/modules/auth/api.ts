import "server-only";

import { BackendError, backendFetch } from "@/shared/api/backend";
import type { Role } from "@/shared/auth/roles";

export type MockUser = { id: string; name: string; roles: Role[] };

/** Usuarios de prueba (solo AUTH_MODE=mock). Endpoint público del backend. */
export function getMockUsers(): Promise<MockUser[]> {
  return backendFetch<MockUser[]>("/auth/mock-users", { auth: false });
}

/**
 * Registra el inicio de sesión en la auditoría del backend (RF-22, ADR-0017).
 * Un 403 (usuario sin roles, S-18) no impide la sesión: no concede acceso a nada y el portal
 * lo lleva a /sin-acceso. Cualquier otro error se propaga y el login se rechaza (fail-closed).
 */
export async function registerLogin(token: string): Promise<void> {
  try {
    await backendFetch<void>("/auth/session", { method: "POST", token });
  } catch (error) {
    if (error instanceof BackendError && error.status === 403) return;
    throw error;
  }
}
