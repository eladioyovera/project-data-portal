import { ModuleGate } from "@/modules/gate";
import { catalogoModule, CatalogoPage } from "@/modules/catalogo";

export default function Page() {
  return (
    <ModuleGate module={catalogoModule}>
      <CatalogoPage />
    </ModuleGate>
  );
}
