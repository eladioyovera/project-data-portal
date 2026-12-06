"use server";

import { redirect } from "next/navigation";

import { getRequestEnv } from "@/shared/config/server-env";
import { safeReturnTo } from "@/shared/auth/return-to";
import { saveSession } from "@/shared/auth/session";

import { getMockUsers, registerLogin } from "./api";

const MOCK_SESSION_SECONDS = 8 * 60 * 60;

/** Login simulado (AUTH_MODE=mock, solo local y test; ADR-0008, ADR-0015). */
export async function mockLogin(formData: FormData): Promise<void> {
  if (getRequestEnv().authMode !== "mock") {
    throw new Error("El login simulado no está habilitado");
  }
  const userId = String(formData.get("userId") ?? "");
  const users = await getMockUsers();
  if (!users.some((u) => u.id === userId)) {
    throw new Error("Usuario de prueba desconocido");
  }
  const token = `mock.${userId}`;
  try {
    // Fail-closed (ADR-0017): sin registro de auditoría no hay sesión.
    await registerLogin(token);
  } catch {
    redirect("/login?error=auditoria");
  }
  await saveSession(token, MOCK_SESSION_SECONDS);
  redirect(safeReturnTo(String(formData.get("returnTo") ?? "/")));
}
