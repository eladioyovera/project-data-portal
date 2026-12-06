import { ModuleGate } from "@/modules/gate";
import { auditoriaModule, AuditoriaPage } from "@/modules/auditoria";

export default function Page() {
  return (
    <ModuleGate module={auditoriaModule}>
      <AuditoriaPage />
    </ModuleGate>
  );
}
