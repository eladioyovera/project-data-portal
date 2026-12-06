import "server-only";

import { connection, NextResponse, type NextRequest } from "next/server";

import { getRequestEnv } from "@/shared/config/server-env";
import { endSessionUrl, finishLogin, startLogin } from "@/shared/auth/oidc";
import { clearSession, saveSession } from "@/shared/auth/session";
import { safeReturnTo } from "@/shared/auth/return-to";

import { registerLogin } from "./api";

/** Redirección a una ruta interna usando la URL pública del portal (APP_BASE_URL). */
function to(path: string, status = 307): NextResponse {
  return NextResponse.redirect(new URL(path, getRequestEnv().appBaseUrl), status);
}

/** GET /auth/login: inicia el login (Entra ID) o muestra el selector (mock). */
export async function loginHandler(request: NextRequest): Promise<NextResponse> {
  await connection(); // siempre por petición: nunca se prerenderiza
  const returnTo = safeReturnTo(request.nextUrl.searchParams.get("returnTo"));
  if (getRequestEnv().authMode === "mock") {
    return to(`/login?returnTo=${encodeURIComponent(returnTo)}`);
  }
  return NextResponse.redirect(await startLogin(returnTo));
}

/** GET /auth/callback: retorno desde Entra ID. */
export async function callbackHandler(request: NextRequest): Promise<NextResponse> {
  await connection(); // siempre por petición: nunca se prerenderiza
  try {
    const result = await finishLogin(request.nextUrl);
    try {
      await registerLogin(result.accessToken); // fail-closed (ADR-0017)
    } catch {
      return to("/login?error=auditoria");
    }
    await saveSession(result.accessToken, result.expiresIn);
    return to(result.returnTo);
  } catch {
    // No se registran detalles: podrían incluir códigos o tokens (RNF-25).
    return to("/login?error=callback");
  }
}

/** POST /auth/logout: borra la sesión local y, con Entra ID, también el SSO. */
export async function logoutHandler(): Promise<NextResponse> {
  await connection(); // siempre por petición: nunca se prerenderiza
  await clearSession();
  if (getRequestEnv().authMode === "entra") {
    return NextResponse.redirect(await endSessionUrl(), 303);
  }
  return to("/login", 303);
}

/** GET /auth/expirada: el backend rechazó el token; se limpia y se vuelve a autenticar. */
export async function expiredHandler(): Promise<NextResponse> {
  await connection(); // siempre por petición: nunca se prerenderiza
  await clearSession();
  // Con Entra ID, la sesión de SSO suele seguir activa: el reingreso es transparente.
  return to(getRequestEnv().authMode === "entra" ? "/auth/login" : "/login?expirada=1");
}
