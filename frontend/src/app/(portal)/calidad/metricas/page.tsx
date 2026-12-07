import { ModuleGate } from "@/modules/gate";
import { calidadModule, MetricasPage } from "@/modules/calidad";

export default function Page() {
  return (
    <ModuleGate module={calidadModule}>
      <MetricasPage />
    </ModuleGate>
  );
}
