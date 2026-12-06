import { NextResponse, type NextRequest } from "next/server";

/**
 * Comprobación optimista (ADR-0015): sin cookie de sesión, redirige a /login.
 * La verificación real ocurre en el servidor (`/me`) y en el backend en cada petición.
 */
const SESSION_COOKIE = "portal_session";

export function proxy(request: NextRequest) {
  if (request.cookies.has(SESSION_COOKIE)) return NextResponse.next();
  const { pathname, search } = request.nextUrl;
  const login = request.nextUrl.clone();
  login.pathname = "/login";
  login.search = `?returnTo=${encodeURIComponent(pathname + search)}`;
  return NextResponse.redirect(login);
}

export const config = {
  // Todo excepto rutas públicas, recursos estáticos y Route Handlers de /auth.
  matcher: ["/((?!login|sin-acceso|auth/|_next/|favicon\\.ico|robots\\.txt).*)"],
};
