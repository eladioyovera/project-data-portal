/** Tipos de la API de pipelines (doc 06 §3.2). */
export type TrafficLight = "ok" | "warning" | "error" | "unknown";
export type RunStatus = "queued" | "in_progress" | "succeeded" | "failed" | "cancelled";

export type PipelineStatus = {
  id: string;
  name: string;
  source: string;
  status: TrafficLight;
  running: boolean;
  last_success: string | null;
  rows_loaded: number | null;
  last_error: string | null;
  captured_at: string;
  stale: boolean;
};

export type PipelineDetail = PipelineStatus & { platform: string; description: string };

export type Run = {
  run_id: string;
  pipeline_id: string;
  status: RunStatus;
  started_at: string;
  ended_at: string | null;
  duration_seconds: number | null;
  rows_loaded: number | null;
  error: { activity: string; message: string } | null;
};

export type Page<T> = { items: T[]; total: number; page: number; page_size: number };

export const FINISHED: ReadonlySet<RunStatus> = new Set(["succeeded", "failed", "cancelled"]);

export const RUN_LABELS: Record<RunStatus, string> = {
  queued: "En cola",
  in_progress: "En curso",
  succeeded: "Exitosa",
  failed: "Fallida",
  cancelled: "Cancelada",
};

export const RUN_TONE: Record<RunStatus, "ok" | "warning" | "error" | "unknown"> = {
  queued: "unknown",
  in_progress: "warning",
  succeeded: "ok",
  failed: "error",
  cancelled: "warning",
};

/** Roles que operan pipelines: detalle, historial y ejecución (doc 06). */
export const OPERATOR_ROLES = ["admin", "data_engineer"] as const;
