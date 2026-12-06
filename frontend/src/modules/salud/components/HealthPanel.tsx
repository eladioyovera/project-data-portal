import { BackendError } from "@/shared/api/backend";
import { StatusBadge } from "@/shared/ui/StatusBadge";

import { getHealth, type Health } from "../api";

const CHECK_LABELS: Record<string, string> = {
  database: "Base del portal (PostgreSQL)",
  pipelines: "Orquestación (ADF / Databricks Jobs)",
  warehouse: "Almacén analítico",
  catalog: "Catálogo (Unity Catalog)",
  dashboards: "Tableros (Power BI)",
};

/** Estado del backend y de sus dependencias (RNF-26). Componente de servidor. */
export async function HealthPanel() {
  let health: Health;
  try {
    health = await getHealth();
  } catch (error) {
    const message = error instanceof BackendError ? error.message : "Error inesperado";
    return (
      <section className="card" aria-labelledby="salud-titulo">
        <h2 id="salud-titulo">Estado de la plataforma</h2>
        <p>
          <StatusBadge tone="error" label="Backend no disponible" /> {message}
        </p>
      </section>
    );
  }

  return (
    <section className="card" aria-labelledby="salud-titulo">
      <h2 id="salud-titulo">Estado de la plataforma</h2>
      <p>
        <StatusBadge
          tone={health.status === "ok" ? "ok" : "warning"}
          label={health.status === "ok" ? "Operativo" : "Degradado"}
        />{" "}
        Versión {health.version} · entorno <strong>{health.environment}</strong> · integraciones{" "}
        <strong>{health.integrations_mode}</strong>
      </p>
      <table className="table">
        <caption className="visually-hidden">Estado de cada dependencia</caption>
        <thead>
          <tr>
            <th scope="col">Dependencia</th>
            <th scope="col">Estado</th>
          </tr>
        </thead>
        <tbody>
          {Object.entries(health.checks).map(([name, status]) => (
            <tr key={name}>
              <td>{CHECK_LABELS[name] ?? name}</td>
              <td>
                <StatusBadge tone={status === "ok" ? "ok" : "error"} />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}

export function HealthPanelSkeleton() {
  return (
    <section className="card" aria-busy="true">
      <h2>Estado de la plataforma</h2>
      <p>Consultando el estado de los servicios…</p>
    </section>
  );
}
