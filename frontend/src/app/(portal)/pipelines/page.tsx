import { ModuleGate } from "@/modules/gate";
import { pipelinesModule, PipelinesPage } from "@/modules/pipelines";

export default function Page() {
  return (
    <ModuleGate module={pipelinesModule}>
      <PipelinesPage />
    </ModuleGate>
  );
}
