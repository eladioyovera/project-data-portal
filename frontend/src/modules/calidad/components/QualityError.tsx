import { BackendError } from "@/shared/api/backend";

/** Mensaje cuando el almacén no responde (p. ej. sin `dbt build`); otros errores siguen su curso. */
export function qualityErrorMessage(error: unknown): string | null {
  if (error instanceof BackendError && error.status >= 502) {
    return "El almacén de datos no respondió. Los resultados de calidad no están disponibles por ahora.";
  }
  return null;
}
