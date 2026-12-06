"use server";

import { redirect } from "next/navigation";

import { BackendError } from "@/shared/api/backend";

import { triggerRun } from "./api";

/** Lanza un pipeline (RF-06). El backend verifica el rol y audita antes de lanzar (ADR-0017). */
export async function launchPipeline(formData: FormData): Promise<void> {
  const pipelineId = String(formData.get("pipelineId") ?? "");
  let runId: string;
  try {
    runId = (await triggerRun(pipelineId)).run_id;
  } catch (error) {
    const code = error instanceof BackendError ? error.code : "ERROR";
    redirect(`/pipelines/${encodeURIComponent(pipelineId)}?error=${encodeURIComponent(code)}`);
  }
  redirect(
    `/pipelines/${encodeURIComponent(pipelineId)}/ejecuciones/${encodeURIComponent(runId)}?lanzada=1`,
  );
}
