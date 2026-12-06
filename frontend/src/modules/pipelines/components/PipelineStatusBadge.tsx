import { StatusBadge } from "@/shared/ui/StatusBadge";

import { RUN_LABELS, RUN_TONE, type RunStatus, type TrafficLight } from "../types";

const LIGHT_LABELS: Record<TrafficLight, string> = {
  ok: "Correcto",
  warning: "Advertencia",
  error: "Con error",
  unknown: "Sin datos",
};

export function TrafficLightBadge({ status }: { status: TrafficLight }) {
  return <StatusBadge tone={status} label={LIGHT_LABELS[status]} />;
}

export function RunStatusBadge({ status }: { status: RunStatus }) {
  return <StatusBadge tone={RUN_TONE[status]} label={RUN_LABELS[status]} />;
}
