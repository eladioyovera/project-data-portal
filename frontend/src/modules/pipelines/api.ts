import "server-only";

import { backendFetch } from "@/shared/api/backend";

import type { Page, PipelineDetail, PipelineStatus, Run } from "./types";

const id = (value: string) => encodeURIComponent(value);

export function getPipelines(): Promise<Page<PipelineStatus>> {
  return backendFetch("/pipelines?page_size=200");
}

export function getPipeline(pipelineId: string): Promise<PipelineDetail> {
  return backendFetch(`/pipelines/${id(pipelineId)}`);
}

export function getRuns(pipelineId: string, page: number, pageSize = 10): Promise<Page<Run>> {
  return backendFetch(`/pipelines/${id(pipelineId)}/runs?page=${page}&page_size=${pageSize}`);
}

export function getRun(pipelineId: string, runId: string): Promise<Run> {
  return backendFetch(`/pipelines/${id(pipelineId)}/runs/${id(runId)}`);
}

export function triggerRun(pipelineId: string): Promise<Run> {
  return backendFetch(`/pipelines/${id(pipelineId)}/run`, {
    method: "POST",
    body: JSON.stringify({ parameters: {} }),
  });
}
