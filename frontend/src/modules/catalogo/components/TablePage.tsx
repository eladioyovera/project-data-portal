import Link from "next/link";
import { Suspense } from "react";

import { BackendError } from "@/shared/api/backend";

import { getLineage, getTable } from "../api";
import { LineageGraph } from "./LineageGraph";

type Params = Promise<{ fullName: string }>;

async function Detail({ params }: { params: Params }) {
  const fullName = decodeURIComponent((await params).fullName);
  let table, lineage;
  try {
    [table, lineage] = await Promise.all([getTable(fullName), getLineage(fullName)]);
  } catch (error) {
    if (error instanceof BackendError && (error.status === 404 || error.status === 400)) {
      return <p role="alert">La tabla «{fullName}» no existe en el catálogo.</p>;
    }
    throw error;
  }
  const restricted = table.columns.some((c) => c.restricted);

  return (
    <>
      <p>
        <Link href="/catalogo">← Catálogo</Link>
      </p>
      <p className="kicker mono">
        {table.catalog}.{table.schema_name}
      </p>
      <h1 className="mono">{table.name}</h1>
      <p className="lead">{table.description || "Sin descripción."}</p>

      <section className="card">
        <dl className="facts">
          <dt>Nombre completo</dt>
          <dd className="mono">{table.full_name}</dd>
          <dt>Propietario</dt>
          <dd>{table.owner || "—"}</dd>
          <dt>Capa</dt>
          <dd className="mono">{table.schema_name}</dd>
          <dt>Datos personales</dt>
          <dd>{table.has_sensitive_columns ? "Sí: tiene columnas sensibles" : "No"}</dd>
        </dl>
        {restricted && (
          <p className="notice" data-testid="restricted-notice">
            Su rol no puede ver los valores de las columnas marcadas como restringidas. El catálogo
            solo muestra su descripción.
          </p>
        )}
      </section>

      <section className="card" aria-labelledby="columnas-titulo">
        <h2 id="columnas-titulo">Columnas ({table.columns.length})</h2>
        <table className="table" data-testid="columns-table">
          <thead>
            <tr>
              <th scope="col">Columna</th>
              <th scope="col">Tipo</th>
              <th scope="col">Descripción</th>
              <th scope="col">Etiquetas</th>
            </tr>
          </thead>
          <tbody>
            {table.columns.map((c) => (
              <tr key={c.name}>
                <td className="mono small">{c.name}</td>
                <td className="mono small muted">{c.data_type}</td>
                <td className="small">{c.description || "—"}</td>
                <td>
                  {c.sensitive && <span className="tag tag--sensitive">Sensible</span>}
                  {c.restricted && <span className="tag tag--restricted">Restringida</span>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <section className="card" aria-labelledby="linaje-titulo">
        <h2 id="linaje-titulo">Linaje</h2>
        <p className="muted small">De las fuentes (izquierda) a los indicadores (derecha).</p>
        <LineageGraph lineage={lineage} />
      </section>
    </>
  );
}

export function TablePage({ params }: { params: Params }) {
  return (
    <Suspense fallback={<p aria-busy="true">Cargando la tabla…</p>}>
      <Detail params={params} />
    </Suspense>
  );
}
