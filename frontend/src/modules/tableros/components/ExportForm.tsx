import { getCurrentUser, hasAnyRole } from "@/shared/auth/current-user";

import { EXPORT_ROLES, type GoldFilters, type ReportId } from "../types";

const ERRORS: Record<string, string> = {
  AUDIT_UNAVAILABLE: "No se pudo registrar la auditoría; el reporte no se generó.",
  REPORT_TOO_LARGE: "El reporte es demasiado grande: acote los filtros.",
  FORBIDDEN: "Su rol no puede exportar reportes.",
};

/** RF-21: exporta a Excel lo que muestra la vista, con sus filtros (ADR-0022). */
export async function ExportForm({
  report,
  filters,
  returnTo,
  error,
}: {
  report: ReportId;
  filters: GoldFilters;
  returnTo: string;
  error?: string;
}) {
  const user = await getCurrentUser();
  if (!hasAnyRole(user, EXPORT_ROLES)) return null;
  return (
    <div className="export">
      {error && (
        <p className="notice" role="alert">
          {ERRORS[error] ?? "No se pudo exportar el reporte."}
        </p>
      )}
      <form method="post" action="/tableros/exportar">
        <input type="hidden" name="report" value={report} />
        <input type="hidden" name="returnTo" value={returnTo} />
        {Object.entries(filters).map(([k, v]) =>
          v === undefined ? null : <input key={k} type="hidden" name={k} value={String(v)} />,
        )}
        <button type="submit" className="button">
          Exportar a Excel
        </button>
      </form>
      <p className="muted small">
        Con los filtros aplicados. La exportación queda registrada en la auditoría.
      </p>
    </div>
  );
}
