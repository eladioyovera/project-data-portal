# ADR-0014: El frontend consume el backend desde el servidor de Next.js (BFF)

- **Estado:** Aceptado
- **Fecha:** 2026-12-06
- **Requerimientos relacionados:** RF-01, RF-03, RNF-02, RNF-04, RNF-30, ADR-0002

## Contexto
ADR-0002 establece que el frontend solo habla con el backend propio, pero no define *desde dónde*: el navegador o el servidor de Next.js. La versión usada (Next.js 16.5, con `cacheComponents` y Partial Prerendering) renderiza en el servidor por defecto y permite leer variables de entorno en tiempo de ejecución. En la fase 1 habrá tokens de Entra ID que conviene no exponer al JavaScript del navegador.

## Decisión
- Las páginas obtienen datos del backend **desde el servidor de Next.js** (componentes de servidor y, para interacciones del cliente, Route Handlers o Server Actions que reenvían al backend). El navegador no llama directamente a la API del backend.
- La URL del backend (`BACKEND_URL`) es una variable **de servidor** leída en tiempo de ejecución (`connection()`), no una variable `NEXT_PUBLIC_`; una sola imagen Docker sirve para todos los entornos.
- El acceso al backend se centraliza en `src/shared/api/backend.ts` (marcado `server-only`), que interpreta el formato uniforme de errores del doc 06.
- Los datos por petición se envuelven en `<Suspense>`, como exige `cacheComponents`: el armazón de la página se prerenderiza y el contenido llega por streaming.
- En la fase 1, la sesión (Auth.js o MSAL) vive en el servidor de Next.js, que adjunta el token de acceso a cada llamada al backend. El backend sigue validando el token en cada petición (RF-03): el BFF no sustituye la autorización del backend.

## Consecuencias
- (+) Los tokens y la URL interna del backend no llegan al navegador.
- (+) El backend no necesita exponerse públicamente: basta con que lo alcance el servidor de Next.js.
- (+) Imagen de frontend única para todos los entornos (`output: 'standalone'`).
- (−) Un salto de red adicional (navegador → Next.js → backend); se compensa con streaming y la caché de estados del backend (RNF-12).
- (−) Las interacciones del cliente requieren un Route Handler o Server Action por operación.

## Alternativas consideradas
- Llamadas del navegador al backend con `NEXT_PUBLIC_API_URL` y token en el cliente: expone tokens al JavaScript y obliga a construir una imagen por entorno.
- `rewrites` de Next.js hacia el backend: oculta la URL pero sigue requiriendo el token en el navegador.
