import "server-only";

import { getServerEnv } from "../config/server-env";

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

/**
 * Llama al backend propio desde el servidor de Next.js. El frontend nunca habla
 * con ADF, Databricks ni Power BI (ADR-0002). La sesión se añadirá en la fase 1.
 */
export async function backendFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const { backendUrl } = await getServerEnv();
  let response: Response;
  try {
    response = await fetch(`${backendUrl}/api/v1${path}`, {
      ...init,
      headers: { Accept: "application/json", ...init?.headers },
      signal: init?.signal ?? AbortSignal.timeout(5000),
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
  return (await response.json()) as T;
}
