import "server-only";

import { getServerEnv } from "../config/server-env";
import { getSession } from "../auth/session";

/** Error con el formato uniforme del backend (doc 06 §1). */
export class BackendError extends Error {
  constructor(
    readonly status: number,
    readonly code: string,
    message: string,
    readonly correlationId: string | null,
  ) {
    super(message);
    this.name = "BackendError";
  }
}

type ErrorBody = { error?: { code?: string; message?: string; correlation_id?: string | null } };

export type BackendRequestInit = RequestInit & {
  /** Adjunta el token de la sesión (por defecto true). Sin sesión válida lanza 401. */
  auth?: boolean;
  /** Token explícito (p. ej. recién obtenido en el login, antes de que exista la cookie). */
  token?: string;
};

/**
 * Llama al backend propio desde el servidor de Next.js (ADR-0002, ADR-0014).
 * El backend vuelve a validar el token en cada petición (RF-03).
 */
export async function backendFetch<T>(path: string, init: BackendRequestInit = {}): Promise<T> {
  const response = await backendRequest(path, init);
  if (response.status === 204) return undefined as T;
  return (await response.json()) as T;
}

/** Descarga un archivo del backend (p. ej. un Excel, ADR-0022). Mismos errores que backendFetch. */
export async function backendFile(
  path: string,
  init: BackendRequestInit = {},
): Promise<{ body: ArrayBuffer; contentType: string; disposition: string | null }> {
  const response = await backendRequest(path, { ...init, accept: "*/*" });
  return {
    body: await response.arrayBuffer(),
    contentType: response.headers.get("Content-Type") ?? "application/octet-stream",
    disposition: response.headers.get("Content-Disposition"),
  };
}

async function backendRequest(
  path: string,
  init: BackendRequestInit & { accept?: string },
): Promise<Response> {
  const { auth = true, token, accept = "application/json", ...requestInit } = init;
  const { backendUrl } = await getServerEnv();
  const headers = new Headers(requestInit.headers);
  headers.set("Accept", accept);
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  } else if (auth) {
    const session = await getSession();
    if (!session)
      throw new BackendError(401, "UNAUTHORIZED", "Sesión inexistente o expirada", null);
    headers.set("Authorization", `Bearer ${session.accessToken}`);
  }
  if (requestInit.body !== undefined && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  let response: Response;
  try {
    response = await fetch(`${backendUrl}/api/v1${path}`, {
      ...requestInit,
      headers,
      signal: requestInit.signal ?? AbortSignal.timeout(5000),
    });
  } catch {
    throw new BackendError(503, "BACKEND_UNAVAILABLE", "No se pudo contactar al backend", null);
  }
  if (!response.ok) {
    const body = (await response.json().catch(() => ({}))) as ErrorBody;
    throw new BackendError(
      response.status,
      body.error?.code ?? "HTTP_ERROR",
      body.error?.message ?? response.statusText,
      body.error?.correlation_id ?? response.headers.get("X-Correlation-ID"),
    );
  }
  return response;
}
