# ADR-0015: OIDC con `openid-client` y sesión en cookie cifrada (sin Auth.js)

- **Estado:** Aceptado
- **Fecha:** 2026-12-06
- **Requerimientos relacionados:** RF-01, RF-02, RF-03, RNF-01, RNF-02, RNF-04, RNF-07, ADR-0007, ADR-0008, ADR-0014

## Contexto
El doc 04 proponía Auth.js (NextAuth) o MSAL para el login con Entra ID. A diciembre de 2026, Auth.js v5 sigue en beta (5.0.0-beta.32) y la v4 estable no está pensada para el App Router de Next.js 16 con `cacheComponents`. MSAL para navegador deja los tokens en el JavaScript del cliente, lo que contradice ADR-0014. El portal necesita: login con Entra ID (y un modo simulado en local), un token de acceso para el backend que no llegue al navegador, y lectura de sesión compatible con `cacheComponents` (sesión dentro de `<Suspense>`).

## Decisión
- **Flujo:** OIDC Authorization Code con PKCE, `state` y `nonce`, implementado en Route Handlers de Next.js (`/auth/login`, `/auth/callback`, `/auth/logout`) con la librería certificada `openid-client` v6. El frontend es un cliente confidencial de Entra ID (con secreto, en el servidor) que pide un token para el alcance de la API del backend (`ENTRA_API_SCOPE`).
- **Sesión:** cookie `httpOnly`, `secure` (fuera de local), `sameSite=lax`, cifrada y firmada con `iron-session` (`SESSION_SECRET`, ≥ 32 caracteres). Contiene solo el token de acceso y su expiración: no se guarda refresh token (la cookie superaría 4 KB). Al expirar el token, el usuario vuelve a `/auth/login`; con la sesión de Entra activa, el reingreso es transparente (SSO).
- **Identidad y roles:** el frontend no interpreta el token. Obtiene usuario y roles de `GET /api/v1/me`, de modo que el backend es la única fuente de verdad (RF-03, RNF-02).
- **Modo simulado (`AUTH_MODE=mock`, solo `ENVIRONMENT=local|test`):** la página de login lista usuarios de prueba (uno por rol), obtenidos de `GET /api/v1/auth/mock-users`. Elegir uno guarda en la sesión el token `mock.<id>`, que solo el verificador simulado del backend acepta. El mismo código de sesión, menú y autorización se ejecuta en ambos modos.
- **Backend:** valida cada petición con un `TokenVerifier` elegido por `AUTH_MODE` (`EntraTokenVerifier`: firma RS256 contra JWKS del tenant, `aud`, `iss` v1 y v2, `exp`, `nbf`; `MockTokenVerifier`: usuarios de prueba). Los routers de módulos exigen autenticación **por defecto**; un módulo debe declararse `public=True` para no exigirla. La autorización fina usa `require_role(...)` en cada endpoint.
- **Protección de rutas en el frontend:** `proxy.ts` hace una comprobación optimista (si no hay cookie de sesión, redirige a `/login`); la comprobación real es la llamada a `/me` en el servidor y, para los datos, la autorización del backend.

## Consecuencias
- (+) Sin dependencias beta en el camino crítico de seguridad; `openid-client` está certificado por la OpenID Foundation.
- (+) Tokens fuera del navegador; un solo origen de roles (el backend).
- (+) El modo simulado ejercita el mismo código que el real, salvo el intercambio con Entra ID.
- (−) Código propio de login (≈ 200 líneas) que hay que mantener y probar.
- (−) Sin refresh token: reingreso transparente al expirar el token (cada 60–90 min), que implica una redirección.

## Alternativas consideradas
- Auth.js v5: API cómoda, pero en beta.
- MSAL en el navegador: tokens en el cliente (contradice ADR-0014).
- Guardar sesiones en servidor (PostgreSQL o Redis): permitiría refresh tokens, pero añade infraestructura que el MVP no necesita. Se puede revisar en H2 con un ADR nuevo.
