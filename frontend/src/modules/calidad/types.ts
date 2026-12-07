/** Tipos de la API de calidad (doc 06 §3.3). */
import type { Role } from "@/shared/auth/roles";

export type TestStatus = "pass" | "warn" | "fail" | "error" | "skipped";
export const TEST_STATUSES: readonly TestStatus[] = ["fail", "error", "warn", "pass", "skipped"];

export type RunSummary = {
  invocation_id: string;
  executed_at: string;
  total: number;
  passed: number;
  warnings: number;
  failed: number;
};

export type TestResult = {
  test: string;
  model: string | null;
  column: string | null;
  status: TestStatus;
  severity: string | null;
  failures: number | null;
  message: string | null;
  duration_seconds: number | null;
};

export type TestPage = {
  items: TestResult[];
  total: number;
  page: number;
  page_size: number;
  run: RunSummary | null;
  models: string[];
};

export type Metric = {
  ingest_id: string;
  ingest_ts: string;
  rows: number;
  duplicates: number;
  rows_with_nulls: number;
  out_of_range: number;
  pct_duplicates: number;
  pct_nulls: number;
  pct_out_of_range: number;
  pct_completeness: number;
};

export type TableMetrics = { table: string; source: string; latest: Metric; trend: Metric[] };

export type PersonView = {
  name: string | null;
  birth: string | null;
  has_document: boolean;
  sources: number;
};

export type DuplicateCandidate = {
  id: string;
  score: number;
  ubigeo: string | null;
  district: string | null;
  status: string;
  detected_at: string;
  person_a: PersonView;
  person_b: PersonView;
};

export type DuplicatePage = {
  items: DuplicateCandidate[];
  total: number;
  page: number;
  page_size: number;
  masked: boolean;
  can_reveal: boolean;
};

/** Roles que ven los candidatos a duplicado (RF-11). */
export const STEWARD_ROLES: readonly Role[] = ["admin", "data_engineer"];
