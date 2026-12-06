import { ModuleGate } from "@/modules/gate";
import { calidadModule, CalidadPage } from "@/modules/calidad";

export default function Page() {
  return (
    <ModuleGate module={calidadModule}>
      <CalidadPage />
    </ModuleGate>
  );
}
