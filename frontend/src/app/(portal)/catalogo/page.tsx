import { ModuleGate } from "@/modules/gate";
import { catalogoModule, CatalogoPage } from "@/modules/catalogo";

export default function Page({ searchParams }: PageProps<"/catalogo">) {
  return (
    <ModuleGate module={catalogoModule}>
      <CatalogoPage searchParams={searchParams} />
    </ModuleGate>
  );
}
