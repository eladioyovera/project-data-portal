import { RoleGate } from "@/modules/gate";
import { DuplicadosPage, QUALITY_STEWARD_ROLES } from "@/modules/calidad";

export default function Page({ searchParams }: PageProps<"/calidad/duplicados">) {
  return (
    <RoleGate roles={QUALITY_STEWARD_ROLES} title="Candidatos a duplicado">
      <DuplicadosPage searchParams={searchParams} />
    </RoleGate>
  );
}
