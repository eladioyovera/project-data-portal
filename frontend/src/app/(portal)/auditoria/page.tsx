import { ModuleGate } from "@/modules/gate";
import { auditoriaModule, AuditoriaPage } from "@/modules/auditoria";

export default function Page({ searchParams }: PageProps<"/auditoria">) {
  return (
    <ModuleGate module={auditoriaModule}>
      <AuditoriaPage searchParams={searchParams} />
    </ModuleGate>
  );
}
