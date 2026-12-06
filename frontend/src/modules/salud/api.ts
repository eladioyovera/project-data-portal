import "server-only";

import { backendFetch } from "@/shared/api/backend";

export type CheckStatus = "ok" | "error";

export type Health = {
  status: "ok" | "degraded";
  version: string;
  environment: string;
  integrations_mode: string;
  auth_mode: string;
  modules: string[];
  checks: Record<string, CheckStatus>;
};

export function getHealth(): Promise<Health> {
  return backendFetch<Health>("/health", { auth: false });
}
