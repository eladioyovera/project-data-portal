import { formatMonth, type FilterOptions, type GoldFilters } from "../types";

function months(min: number | null, max: number | null): number[] {
  if (!min || !max) return [];
  const out: number[] = [];
  for (let m = min; m <= max; m = m % 100 === 12 ? m + 89 : m + 1) out.push(m);
  return out;
}

/** Filtros en una fila sobre los gráficos (formulario GET: la URL guarda la vista). */
export function FiltersForm({
  action,
  filters,
  options,
  period,
}: {
  action: string;
  filters: GoldFilters;
  options: FilterOptions;
  period: boolean;
}) {
  const all = months(options.mes_min, options.mes_max);
  return (
    <form className="filters" method="get" action={action} aria-label="Filtros del tablero">
      <label>
        Portafolio
        <select name="portafolio" defaultValue={filters.portafolio ?? ""}>
          <option value="">Todos</option>
          {options.portafolios.map((p) => (
            <option key={p} value={p}>
              {p}
            </option>
          ))}
        </select>
      </label>
      {period && (
        <>
          <label>
            Región
            <select name="departamento" defaultValue={filters.departamento ?? ""}>
              <option value="">Todas</option>
              {options.departamentos.map((d) => (
                <option key={d} value={d}>
                  {d}
                </option>
              ))}
            </select>
          </label>
          <label>
            Desde
            <select name="desde" defaultValue={filters.desde ?? ""}>
              <option value="">Inicio</option>
              {all.map((m) => (
                <option key={m} value={m}>
                  {formatMonth(m)}
                </option>
              ))}
            </select>
          </label>
          <label>
            Hasta
            <select name="hasta" defaultValue={filters.hasta ?? ""}>
              <option value="">Último mes</option>
              {all.map((m) => (
                <option key={m} value={m}>
                  {formatMonth(m)}
                </option>
              ))}
            </select>
          </label>
        </>
      )}
      <button type="submit" className="link-button">
        Aplicar filtros
      </button>
    </form>
  );
}
