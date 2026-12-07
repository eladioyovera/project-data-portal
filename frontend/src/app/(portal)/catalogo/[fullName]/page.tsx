import { ModuleGate } from "@/modules/gate";
import { catalogoModule, TablePage } from "@/modules/catalogo";

export default function Page({ params }: PageProps<"/catalogo/[fullName]">) {
  return (
    <ModuleGate module={catalogoModule}>
      <TablePage params={params} />
    </ModuleGate>
  );
}
