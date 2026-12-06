import { RoleGate } from "@/modules/gate";
import { PIPELINE_OPERATOR_ROLES, RunDetailPage } from "@/modules/pipelines";

export default function Page({
  params,
  searchParams,
}: PageProps<"/pipelines/[id]/ejecuciones/[runId]">) {
  return (
    <RoleGate roles={PIPELINE_OPERATOR_ROLES} title="Detalle de ejecución">
      <RunDetailPage params={params} searchParams={searchParams} />
    </RoleGate>
  );
}
