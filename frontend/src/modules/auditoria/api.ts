import "server-only";

import { backendFetch } from "@/shared/api/backend";

import { toBackendParams, type AuditPage, type AuditQuery } from "./types";

export function searchEvents(query: AuditQuery): Promise<AuditPage> {
  return backendFetch(`/audit/events?${toBackendParams(query)}`);
}
