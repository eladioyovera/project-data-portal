import "server-only";

import { backendFetch, backendFile } from "@/shared/api/backend";

import {
  filtersQuery,
  type ClassificationDemo,
  type Dashboard,
  type Embed,
  type GoldFilters,
  type Indicator,
  type ReportId,
  type ResultsDemo,
} from "./types";

const id = (value: string) => encodeURIComponent(value);

export function getDashboards(): Promise<Dashboard[]> {
  return backendFetch("/dashboards");
}

export function getEmbed(dashboardId: string): Promise<Embed> {
  return backendFetch(`/dashboards/${id(dashboardId)}/embed`);
}

export function getDemoData(
  dashboardId: string,
  filters: GoldFilters,
): Promise<ClassificationDemo | ResultsDemo> {
  return backendFetch(`/dashboards/${id(dashboardId)}/demo-data?${filtersQuery(filters)}`);
}

export function getIndicators(portafolio?: number): Promise<Indicator[]> {
  return backendFetch(`/indicators${portafolio ? `?portafolio=${portafolio}` : ""}`);
}

/** El backend audita `report.export` antes de entregar el archivo (ADR-0022). */
export function exportReport(report: ReportId, filters: GoldFilters) {
  return backendFile("/reports/export", {
    method: "POST",
    body: JSON.stringify({ report, format: "xlsx", filters }),
    signal: AbortSignal.timeout(30_000),
  });
}
