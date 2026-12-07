import { StatusBadge, type Tone } from "@/shared/ui/StatusBadge";

import type { TestStatus } from "../types";

const TONES: Record<TestStatus, Tone> = {
  pass: "ok",
  warn: "warning",
  fail: "error",
  error: "error",
  skipped: "unknown",
};

export const TEST_LABELS: Record<TestStatus, string> = {
  pass: "Aprobada",
  warn: "Advertencia",
  fail: "Fallida",
  error: "Error",
  skipped: "Omitida",
};

export function TestStatusBadge({ status }: { status: TestStatus }) {
  return <StatusBadge tone={TONES[status]} label={TEST_LABELS[status]} />;
}
