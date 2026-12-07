import { ModuleGate } from "@/modules/gate";
import { calidadModule, CalidadPage } from "@/modules/calidad";

export default function Page({ searchParams }: PageProps<"/calidad">) {
  return (
    <ModuleGate module={calidadModule}>
      <CalidadPage searchParams={searchParams} />
    </ModuleGate>
  );
}
