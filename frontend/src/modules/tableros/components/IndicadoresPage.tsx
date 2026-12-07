import Link from "next/link";
import { Suspense } from "react";

import { getIndicators } from "../api";
import { ExportForm } from "./ExportForm";
import { IndicatorTable } from "./IndicatorTable";

type SearchParams = Promise<Record<string, string | string[] | undefined>>;

async function Content({ searchParams }: { searchParams: SearchParams }) {
  const query = await searchParams;
  const error = typeof query.error === "string" ? query.error : undefined;
  const indicators = await getIndicators();
  return (
    <>
      <ExportForm
        report="indicadores"
        filters={{}}
        returnTo="/tableros/indicadores"
        error={error}
      />
      {(["operativo", "resultado"] as const).map((tipo) => (
        <section key={tipo} className="card" aria-labelledby={`ind-${tipo}`}>
          <h2 id={`ind-${tipo}`}>
            Indicadores {tipo === "operativo" ? "operativos" : "de resultado"}
          </h2>
          <IndicatorTable
            indicators={indicators.filter((i) => i.tipo === tipo)}
            testId={`indicadores-${tipo}`}
          />
        </section>
      ))}
    </>
  );
}

/** RF-20: indicadores con definición documentada y valor por portafolio. */
export function IndicadoresPage({ searchParams }: { searchParams: SearchParams }) {
  return (
    <>
      <p>
        <Link href="/tableros">← Tableros</Link>
      </p>
      <h1>Indicadores</h1>
      <p className="lead">
        Fórmula, fuente, periodicidad y responsable de cada indicador, con su valor por portafolio.
      </p>
      <Suspense fallback={<p aria-busy="true">Cargando los indicadores…</p>}>
        <Content searchParams={searchParams} />
      </Suspense>
    </>
  );
}
