import { RoleGate } from "@/modules/gate";
import { PIPELINE_OPERATOR_ROLES, PipelineDetailPage } from "@/modules/pipelines";

export default function Page({ params, searchParams }: PageProps<"/pipelines/[id]">) {
  return (
    <RoleGate roles={PIPELINE_OPERATOR_ROLES} title="Detalle de pipeline">
      <PipelineDetailPage params={params} searchParams={searchParams} />
    </RoleGate>
  );
}
