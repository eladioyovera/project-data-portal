/** Tipos de la API de tableros, indicadores y reportes (doc 06 §3.5). */
import type { Role } from "@/shared/auth/roles";

export type Dashboard = { id: string; title: string; description: string; platform: string };
export type Embed = { type: "powerbi" | "link" | "demo"; embed_url: string | null };

export type GoldFilters = {
  portafolio?: number;
  departamento?: string;
  desde?: number;
  hasta?: number;
};

export type FilterOptions = {
  portafolios: number[];
  departamentos: string[];
  mes_min: number | null;
  mes_max: number | null;
};

export type Count = { label: string; value: number };

export type ClassificationDemo = {
  kind: "clasificacion";
  filters: GoldFilters;
  options: FilterOptions;
  corte: number | null;
  total: number;
  por_nivel: Count[];
  por_linea: Count[];
  por_tipo: Count[];
  linea_por_nivel: { linea: string; nivel: string; value: number }[];
  evolucion: { anio_mes: number; nivel: string; value: number }[];
};

export type VariableResult = {
  portafolio: number;
  variable_codigo: string;
  variable_nombre: string;
  unidad: string;
  emprendimientos: number;
  promedio_base: number;
  promedio_salida: number;
  cambio_absoluto: number;
  cambio_porcentual: number | null;
};

export type IndicatorValue = {
  portafolio: number;
  valor: number | null;
  numerador: number | null;
  denominador: number | null;
  emprendimientos: number | null;
  fecha_corte: string | null;
};

export type Indicator = {
  codigo: string;
  nombre: string;
  tipo: string;
  formula: string;
  fuente: string;
  periodicidad: string;
  responsable: string;
  unidad: string;
  valores: IndicatorValue[];
};

export type ResultsDemo = {
  kind: "resultados";
  filters: GoldFilters;
  options: FilterOptions;
  variables: VariableResult[];
  indicadores: Indicator[];
};

export type ReportId = "clasificacion" | "resultados" | "indicadores";

/** Niveles de avance en su orden (ordinal, no alfabético). */
export const NIVELES = ["Inicial", "En desarrollo", "Consolidado"] as const;

/** Roles que exportan reportes (RF-21). */
export const EXPORT_ROLES: readonly Role[] = ["admin", "analyst", "viewer"];

const int = (v: unknown, min: number, max: number) => {
  const n = typeof v === "string" && /^\d+$/.test(v) ? Number(v) : NaN;
  return n >= min && n <= max ? n : undefined;
};
const month = (v: unknown) => {
  const n = int(v, 200001, 210012);
  return n !== undefined && n % 100 >= 1 && n % 100 <= 12 ? n : undefined;
};

/** Lee filtros de la URL o de un formulario; descarta lo que el backend rechazaría. */
export function parseFilters(get: (key: string) => unknown): GoldFilters {
  const departamento = get("departamento");
  return {
    portafolio: int(get("portafolio"), 2000, 2100),
    departamento:
      typeof departamento === "string" && /^[A-ZÁÉÍÓÚÑ ]{2,40}$/.test(departamento)
        ? departamento
        : undefined,
    desde: month(get("desde")),
    hasta: month(get("hasta")),
  };
}

export function filtersQuery(filters: GoldFilters): URLSearchParams {
  const q = new URLSearchParams();
  for (const [k, v] of Object.entries(filters)) if (v !== undefined) q.set(k, String(v));
  return q;
}

/** 202412 → «dic 2024». */
export function formatMonth(m: number | null | undefined): string {
  if (!m) return "—";
  const d = new Date(Date.UTC(Math.floor(m / 100), (m % 100) - 1, 1));
  return new Intl.DateTimeFormat("es-PE", { month: "short", year: "numeric", timeZone: "UTC" })
    .format(d)
    .replace(".", "");
}
