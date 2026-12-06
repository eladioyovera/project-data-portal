import "server-only";

import { connection } from "next/server";

export type AuthMode = "mock" | "entra";

export type ServerEnv = {
  environment: string;
  backendUrl: string;
  authMode: AuthMode;
  appBaseUrl: string;
  sessionSecret: string;
  secureCookies: boolean;
  entra: { tenantId: string; clientId: string; clientSecret: string; apiScope: string };
};

const MOCK_AUTH_ENVIRONMENTS = new Set(["local", "test"]);

/** Valida la configuración de servidor (RNF-01, RNF-04, ADR-0008). Exportada para pruebas. */
export function parseServerEnv(env: Record<string, string | undefined>): ServerEnv {
  const environment = env.ENVIRONMENT ?? "local";
  const authMode = (env.AUTH_MODE ?? "mock") as AuthMode;
  if (authMode !== "mock" && authMode !== "entra") {
    throw new Error(`AUTH_MODE inválido: ${authMode}`);
  }
  if (authMode === "mock" && !MOCK_AUTH_ENVIRONMENTS.has(environment)) {
    throw new Error(
      `AUTH_MODE=mock solo está permitido con ENVIRONMENT=local o test (actual: ${environment}). Ver ADR-0008.`,
    );
  }
  const sessionSecret = env.SESSION_SECRET ?? "";
  if (sessionSecret.length < 32) {
    throw new Error("SESSION_SECRET debe tener al menos 32 caracteres (ADR-0015).");
  }
  const entra = {
    tenantId: env.ENTRA_TENANT_ID ?? "",
    clientId: env.ENTRA_FRONTEND_CLIENT_ID ?? "",
    clientSecret: env.ENTRA_FRONTEND_CLIENT_SECRET ?? "",
    apiScope: env.ENTRA_API_SCOPE ?? "",
  };
  if (authMode === "entra") {
    const missing = Object.entries({
      ENTRA_TENANT_ID: entra.tenantId,
      ENTRA_FRONTEND_CLIENT_ID: entra.clientId,
      ENTRA_FRONTEND_CLIENT_SECRET: entra.clientSecret,
      ENTRA_API_SCOPE: entra.apiScope,
    })
      .filter(([, v]) => !v)
      .map(([k]) => k);
    if (missing.length) throw new Error(`AUTH_MODE=entra requiere: ${missing.join(", ")}`);
  }
  return {
    environment,
    backendUrl: env.BACKEND_URL ?? "http://localhost:8000",
    authMode,
    appBaseUrl: (env.APP_BASE_URL ?? "http://localhost:3000").replace(/\/$/, ""),
    sessionSecret,
    secureCookies: !MOCK_AUTH_ENVIRONMENTS.has(environment),
    entra,
  };
}

/** Lee las variables en tiempo de ejecución, para renderizado (una imagen para todos los entornos). */
export async function getServerEnv(): Promise<ServerEnv> {
  await connection();
  return parseServerEnv(process.env);
}

/** Variante para Route Handlers y Server Actions, que ya se ejecutan por petición. */
export function getRequestEnv(): ServerEnv {
  return parseServerEnv(process.env);
}
