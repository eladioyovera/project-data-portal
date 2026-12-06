import { Suspense } from "react";

import { AutoRefresh } from "@/shared/ui/AutoRefresh";

import { pipelinesModule } from "../module";
import { StatusTable } from "./StatusTable";

export function PipelinesPage() {
  return (
    <>
      <h1>{pipelinesModule.title}</h1>
      <p className="lead">{pipelinesModule.description}</p>
      <Suspense fallback={<p aria-busy="true">Consultando el estado de los pipelines…</p>}>
        <StatusTable />
      </Suspense>
      <AutoRefresh seconds={30} />
    </>
  );
}
