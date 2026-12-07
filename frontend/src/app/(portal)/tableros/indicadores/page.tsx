import { ModuleGate } from "@/modules/gate";
import { IndicadoresPage, tablerosModule } from "@/modules/tableros";

export default function Page({ searchParams }: PageProps<"/tableros/indicadores">) {
  return (
    <ModuleGate module={tablerosModule}>
      <IndicadoresPage searchParams={searchParams} />
    </ModuleGate>
  );
}
