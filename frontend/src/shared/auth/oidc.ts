import "server-only";

import { sealData, unsealData } from "iron-session";
import { cookies } from "next/headers";
import * as client from "openid-client";

import { getRequestEnv, type ServerEnv } from "../config/server-env";
import { safeReturnTo } from "./return-to";

/**
 * Login OIDC con Entra ID: Authorization Code + PKCE + state + nonce (ADR-0015).
 * Solo se usa con AUTH_MODE=entra.
 */
const FLOW_COOKIE = "portal_oidc";
const FLOW_TTL_SECONDS = 600;

type Flow = { verifier: string; state: string; nonce: string; returnTo: string };

let configPromise: Promise<client.Configuration> | null = null;

function getConfig(env: ServerEnv): Promise<client.Configuration> {
  configPromise ??= client
    .discovery(
      new URL(`https://login.microsoftonline.com/${env.entra.tenantId}/v2.0`),
      env.entra.clientId,
      undefined,
      client.ClientSecretPost(env.entra.clientSecret),
    )
    .catch((error: unknown) => {
      configPromise = null; // reintentar en la próxima petición
      throw error;
    });
  return configPromise;
}

function callbackUrl(env: ServerEnv): string {
  return `${env.appBaseUrl}/auth/callback`;
}

/** Construye la URL de autorización y guarda el estado del flujo en una cookie cifrada. */
export async function startLogin(returnTo: string | null): Promise<URL> {
  const env = getRequestEnv();
  const config = await getConfig(env);
  const flow: Flow = {
    verifier: client.randomPKCECodeVerifier(),
    state: client.randomState(),
    nonce: client.randomNonce(),
    returnTo: safeReturnTo(returnTo),
  };
  (await cookies()).set(
    FLOW_COOKIE,
    await sealData(flow, { password: env.sessionSecret, ttl: FLOW_TTL_SECONDS }),
    {
      httpOnly: true,
      secure: env.secureCookies,
      sameSite: "lax",
      path: "/auth",
      maxAge: FLOW_TTL_SECONDS,
    },
  );
  return client.buildAuthorizationUrl(config, {
    redirect_uri: callbackUrl(env),
    scope: `openid profile ${env.entra.apiScope}`,
    response_type: "code",
    code_challenge: await client.calculatePKCECodeChallenge(flow.verifier),
    code_challenge_method: "S256",
    state: flow.state,
    nonce: flow.nonce,
  });
}

export type CallbackResult = { accessToken: string; expiresIn: number; returnTo: string };

/** Valida state/nonce/PKCE e intercambia el código por el token de acceso del backend. */
export async function finishLogin(currentUrl: URL): Promise<CallbackResult> {
  const env = getRequestEnv();
  const jar = await cookies();
  const raw = jar.get(FLOW_COOKIE)?.value;
  jar.delete({ name: FLOW_COOKIE, path: "/auth" });
  const flow = raw ? await unsealData<Partial<Flow>>(raw, { password: env.sessionSecret }) : {};
  if (!flow.verifier || !flow.state || !flow.nonce) {
    throw new Error("Flujo de login inexistente o expirado");
  }
  const config = await getConfig(env);
  // La URL pública (APP_BASE_URL) puede diferir de la interna del contenedor.
  const publicUrl = new URL(`${callbackUrl(env)}${currentUrl.search}`);
  const tokens = await client.authorizationCodeGrant(config, publicUrl, {
    pkceCodeVerifier: flow.verifier,
    expectedState: flow.state,
    expectedNonce: flow.nonce,
    idTokenExpected: true,
  });
  return {
    accessToken: tokens.access_token,
    expiresIn: tokens.expires_in ?? 3600,
    returnTo: safeReturnTo(flow.returnTo),
  };
}

/** URL de cierre de sesión en Entra ID (cierra también el SSO). */
export async function endSessionUrl(): Promise<URL> {
  const env = getRequestEnv();
  const config = await getConfig(env);
  return client.buildEndSessionUrl(config, { post_logout_redirect_uri: `${env.appBaseUrl}/login` });
}
