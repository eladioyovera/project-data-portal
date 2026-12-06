import { defineConfig, devices } from "@playwright/test";

/**
 * Pruebas e2e de flujos críticos (CLAUDE.md): login por rol, menú por rol y acceso denegado.
 * Corren contra el stack levantado con `docker compose up` (AUTH_MODE=mock).
 */
export default defineConfig({
  testDir: "./e2e",
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  reporter: process.env.CI ? [["github"], ["list"]] : "list",
  use: {
    baseURL: process.env.E2E_BASE_URL ?? "http://localhost:3000",
    trace: "retain-on-failure",
    locale: "es-PE",
  },
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
});
