import { ModuleGate } from "@/modules/gate";
import { administracionModule, AdministracionPage } from "@/modules/administracion";

export default function Page() {
  return (
    <ModuleGate module={administracionModule}>
      <AdministracionPage />
    </ModuleGate>
  );
}
