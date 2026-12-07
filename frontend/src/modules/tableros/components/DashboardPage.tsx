import Link from "next/link";
import { Suspense } from "react";

import { BackendError } from "@/shared/api/backend";

import { getDashboards, getDemoData, getEmbed } from "../api";
import { filtersQuery, parseFilters } from "../types";
import { ClassificationView } from "./ClassificationView";
import { ExportForm } from "./ExportForm";
import { FiltersForm } from "./FiltersForm";
import { ResultsView } from "./ResultsView";

type Props = {
  params: Promise<{ id: string }>;
  searchParams: Promise<Record<string, string | string[] | undefined>>;
};

async function Detail({ params, searchParams }: Props) {
  const [{ id }, query] = await Promise.all([params, searchParams]);
  const filters = parseFilters((k) => query[k]);
  const error = typeof query.error === "string" ? query.error : undefined;
  const dashboard = (await getDashboards()).find((d) => d.id === id);
  if (!dashboard) return <p role="alert">El tablero «{id}» no existe o su rol no tiene acceso.</p>;

  const embed = await getEmbed(id);
  const header = (
    <>
      <p>
        <Link href="/tableros">← Tableros</Link>
      </p>
      <h1>{dashboard.title}</h1>
      <p className="lead">{dashboard.description}</p>
    </>
  );
  if (embed.type !== "demo") {
    // H2: embebido de Power BI o enlace a Databricks (RF-17). En H1 solo existe la demostración.
    return (
      <>
        {header}
        <p className="notice">El tablero se abre en {dashboard.platform}.</p>
      </>
    );
  }

  let data;
  try {
    data = await getDemoData(id, filters);
  } catch (e) {
    if (e instanceof BackendError && e.status >= 502) {
      return (
        <>
          {header}
          <p className="notice" role="alert">
            El almacén de datos no respondió. El tablero no está disponible por ahora.
          </p>
        </>
      );
    }
    throw e;
  }
  const qs = filtersQuery(data.filters).toString();
  const returnTo = `/tableros/${id}${qs ? `?${qs}` : ""}`;

  return (
    <>
      {header}
      <p className="notice small" data-testid="demo-notice">
        Vista de demostración con datos sintéticos de la capa gold. En el piloto, este tablero se
        abre embebido desde Power BI.
      </p>
      <div className="toolbar">
        <FiltersForm
          action={`/tableros/${id}`}
          filters={data.filters}
          options={data.options}
          period={data.kind === "clasificacion"}
        />
        <ExportForm report={data.kind} filters={data.filters} returnTo={returnTo} error={error} />
      </div>
      {data.kind === "clasificacion" ? (
        <ClassificationView data={data} />
      ) : (
        <ResultsView data={data} />
      )}
    </>
  );
}

export function DashboardPage(props: Props) {
  return (
    <Suspense fallback={<p aria-busy="true">Cargando el tablero…</p>}>
      <Detail {...props} />
    </Suspense>
  );
}
