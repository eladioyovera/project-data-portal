import { ModuleGate } from "@/modules/gate";
import { tablerosModule, TablerosPage } from "@/modules/tableros";

export default function Page() {
  return (
    <ModuleGate module={tablerosModule}>
      <TablerosPage />
    </ModuleGate>
  );
}
