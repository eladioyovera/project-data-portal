/** Tipos de la API de auditoría (doc 06 §3.6, §4). */
export const ACTIONS = {
  "auth.login": "Inicio de sesión",
  "pipeline.run": "Lanzamiento de pipeline",
  "data.view_sensitive": "Consulta de datos sensibles",
  "report.export": "Exportación de reporte",
  "admin.connection_update": "Cambio de conexión",
  "quality.duplicate_decision": "Decisión sobre duplicado",
} as const;

export type AuditActionId = keyof typeof ACTIONS;

export type AuditEvent = {
  id: number;
  occurred_at: string;
  user_oid: string;
  user_email: string | null;
  action: AuditActionId;
  resource_type: string | null;
  resource_id: string | null;
  details: Record<string, unknown> | null;
  correlation_id: string | null;
};

export type AuditPage = { items: AuditEvent[]; total: number; page: number; page_size: number };

export type AuditQuery = {
  email?: string;
  action?: AuditActionId;
  desde?: string; // AAAA-MM-DD (día en hora de Lima)
  hasta?: string; // AAAA-MM-DD, incluido
  page: number;
};

const DAY = /^\d{4}-\d{2}-\d{2}$/;

export function parseAuditQuery(q: Record<string, string | string[] | undefined>): AuditQuery {
  const one = (k: string) => (typeof q[k] === "string" ? (q[k] as string).trim() : "");
  const email = one("email");
  const action = one("action");
  return {
    email: email && email.length <= 254 ? email : undefined,
    action: action in ACTIONS ? (action as AuditActionId) : undefined,
    desde: DAY.test(one("desde")) ? one("desde") : undefined,
    hasta: DAY.test(one("hasta")) ? one("hasta") : undefined,
    page: Math.max(1, Number(one("page")) || 1),
  };
}

/** Parámetros del backend: días de Lima (UTC−5) a instantes ISO; `hasta` incluye el día. */
export function toBackendParams(query: AuditQuery, pageSize = 25): URLSearchParams {
  const p = new URLSearchParams({ page: String(query.page), page_size: String(pageSize) });
  if (query.email) p.set("user_email", query.email);
  if (query.action) p.set("action", query.action);
  if (query.desde) p.set("desde", `${query.desde}T00:00:00-05:00`);
  if (query.hasta) {
    const next = new Date(`${query.hasta}T00:00:00-05:00`);
    next.setUTCDate(next.getUTCDate() + 1);
    p.set("hasta", next.toISOString());
  }
  return p;
}
