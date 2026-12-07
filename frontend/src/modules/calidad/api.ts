import "server-only";

import { backendFetch } from "@/shared/api/backend";

import type { DuplicatePage, RunSummary, TableMetrics, TestPage, TestStatus } from "./types";

export function getRuns(): Promise<RunSummary[]> {
  return backendFetch("/quality/runs");
}

export function getTests(filters: {
  invocationId?: string;
  status?: TestStatus;
  model?: string;
  page: number;
}): Promise<TestPage> {
  const q = new URLSearchParams({ page: String(filters.page), page_size: "50" });
  if (filters.invocationId) q.set("invocation_id", filters.invocationId);
  if (filters.status) q.set("status", filters.status);
  if (filters.model) q.set("model", filters.model);
  return backendFetch(`/quality/tests?${q}`);
}

export function getMetrics(): Promise<TableMetrics[]> {
  return backendFetch("/quality/metrics");
}

/** Con `reveal`, el backend audita `data.view_sensitive` antes de responder (ADR-0020). */
export function getDuplicates(page: number, reveal: boolean): Promise<DuplicatePage> {
  const q = new URLSearchParams({ page: String(page), page_size: "25" });
  if (reveal) q.set("revelar", "true");
  return backendFetch(`/quality/duplicates?${q}`);
}
