import { describe, expect, it } from "vitest";

import { parseServerEnv } from "./server-env";

const SECRET = "x".repeat(32);

describe("parseServerEnv (RNF-01, ADR-0008, ADR-0015)", () => {
  it("permite AUTH_MODE=mock solo en local y test", () => {
    for (const ENVIRONMENT of ["local", "test"]) {
      expect(
        parseServerEnv({ ENVIRONMENT, AUTH_MODE: "mock", SESSION_SECRET: SECRET }).authMode,
      ).toBe("mock");
    }
    for (const ENVIRONMENT of ["dev", "pilot", "prod"]) {
      expect(() =>
        parseServerEnv({ ENVIRONMENT, AUTH_MODE: "mock", SESSION_SECRET: SECRET }),
      ).toThrow(/AUTH_MODE=mock solo está permitido/);
    }
  });

  it("exige un SESSION_SECRET de al menos 32 caracteres", () => {
    expect(() => parseServerEnv({ SESSION_SECRET: "corto" })).toThrow(/SESSION_SECRET/);
  });

  it("AUTH_MODE=entra exige la configuración de Entra ID", () => {
    expect(() =>
      parseServerEnv({ ENVIRONMENT: "prod", AUTH_MODE: "entra", SESSION_SECRET: SECRET }),
    ).toThrow(
      /ENTRA_TENANT_ID, ENTRA_FRONTEND_CLIENT_ID, ENTRA_FRONTEND_CLIENT_SECRET, ENTRA_API_SCOPE/,
    );
  });

  it("cookies seguras fuera de local y test", () => {
    const entra = {
      ENVIRONMENT: "prod",
      AUTH_MODE: "entra",
      SESSION_SECRET: SECRET,
      ENTRA_TENANT_ID: "t",
      ENTRA_FRONTEND_CLIENT_ID: "c",
      ENTRA_FRONTEND_CLIENT_SECRET: "s",
      ENTRA_API_SCOPE: "api://portal/access_as_user",
    };
    expect(parseServerEnv(entra).secureCookies).toBe(true);
    expect(parseServerEnv({ SESSION_SECRET: SECRET }).secureCookies).toBe(false);
  });
});
