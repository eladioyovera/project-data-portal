/**
 * Normaliza el destino tras el login para evitar redirecciones abiertas (RNF-07):
 * solo rutas internas absolutas ("/x"), nunca "//host" ni "/\\host" ni URLs completas.
 */
export function safeReturnTo(value: string | null | undefined): string {
  if (!value || !value.startsWith("/") || value.startsWith("//") || value.startsWith("/\\")) {
    return "/";
  }
  if (value.startsWith("/auth/") || value === "/login") return "/";
  return value;
}
