import "server-only";

import { sealData, unsealData } from "iron-session";
import { cookies } from "next/headers";

import { getRequestEnv, getServerEnv, type ServerEnv } from "../config/server-env";

/**
 * Sesión en cookie cifrada (ADR-0015). Solo guarda el token de acceso para el backend
 * y su expiración; la identidad y los roles se piden al backend (`/me`).
 */
export type Session = { accessToken: string; expiresAt: number };

export const SESSION_COOKIE = "portal_session";
const MAX_SESSION_SECONDS = 8 * 60 * 60;

function isValid(session: Partial<Session>): session is Session {
  return (
    typeof session.accessToken === "string" &&
    typeof session.expiresAt === "number" &&
    session.expiresAt > Date.now()
  );
}

async function read(env: ServerEnv): Promise<Session | null> {
  const raw = (await cookies()).get(SESSION_COOKIE)?.value;
  if (!raw) return null;
  // unsealData devuelve {} si la cookie fue alterada o expiró.
  const session = await unsealData<Partial<Session>>(raw, { password: env.sessionSecret });
  return isValid(session) ? session : null;
}

/** Lectura de sesión durante el renderizado (dentro de <Suspense>). */
export async function getSession(): Promise<Session | null> {
  return read(await getServerEnv());
}

/** Lectura de sesión en Route Handlers y Server Actions. */
export async function getRequestSession(): Promise<Session | null> {
  return read(getRequestEnv());
}

/** Solo en Route Handlers o Server Actions (no se pueden fijar cookies al renderizar). */
export async function saveSession(accessToken: string, expiresInSeconds: number): Promise<void> {
  const env = getRequestEnv();
  const ttl = Math.max(60, Math.min(expiresInSeconds, MAX_SESSION_SECONDS));
  const sealed = await sealData(
    { accessToken, expiresAt: Date.now() + ttl * 1000 } satisfies Session,
    {
      password: env.sessionSecret,
      ttl,
    },
  );
  (await cookies()).set(SESSION_COOKIE, sealed, {
    httpOnly: true,
    secure: env.secureCookies,
    sameSite: "lax",
    path: "/",
    maxAge: ttl,
  });
}

export async function clearSession(): Promise<void> {
  (await cookies()).delete(SESSION_COOKIE);
}
