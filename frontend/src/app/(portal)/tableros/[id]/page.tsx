import { ModuleGate } from "@/modules/gate";
import { DashboardPage, tablerosModule } from "@/modules/tableros";

export default function Page({ params, searchParams }: PageProps<"/tableros/[id]">) {
  return (
    <ModuleGate module={tablerosModule}>
      <DashboardPage params={params} searchParams={searchParams} />
    </ModuleGate>
  );
}
