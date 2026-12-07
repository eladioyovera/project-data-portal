import Link from "next/link";
import { Suspense } from "react";

import { tablerosModule } from "../module";
import { getDashboards } from "../api";

async function List() {
  const dashboards = await getDashboards();
  return (
    <ul className="dashboard-list" data-testid="dashboard-list">
      {dashboards.map((d) => (
        <li key={d.id} className="card">
          <h2>
            <Link href={`/tableros/${d.id}`}>{d.title}</Link>
          </h2>
          <p className="muted">{d.description}</p>
        </li>
      ))}
      <li className="card">
        <h2>
          <Link href="/tableros/indicadores">Indicadores</Link>
        </h2>
        <p className="muted">
          Indicadores operativos y de resultado, con su fórmula, fuente y periodicidad (RF-20)
        </p>
      </li>
      {dashboards.length === 0 && <li className="muted">Su rol no tiene tableros asignados.</li>}
    </ul>
  );
}

/** RF-17: acceso único a los tableros permitidos para el rol. */
export function TablerosPage() {
  return (
    <>
      <h1>{tablerosModule.title}</h1>
      <p className="lead">{tablerosModule.description}</p>
      <Suspense fallback={<p aria-busy="true">Cargando los tableros…</p>}>
        <List />
      </Suspense>
    </>
  );
}
