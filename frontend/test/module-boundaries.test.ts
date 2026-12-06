/**
 * Verifica que las reglas de ESLint detectan violaciones de frontera (ADR-0011, RNF-23).
 * Si alguien debilita eslint.config.mjs, esta prueba falla.
 */
import { ESLint } from "eslint";
import { describe, expect, it } from "vitest";

const eslint = new ESLint({ cwd: process.cwd() });

async function restrictedImportErrors(code: string, filePath: string): Promise<number> {
  const [result] = await eslint.lintText(code, { filePath });
  return result.messages.filter((m) => m.ruleId === "no-restricted-imports").length;
}

describe("fronteras entre módulos", () => {
  it("permite la API pública de otro módulo", async () => {
    const code = 'export { HealthPanel } from "@/modules/salud";\n';
    expect(await restrictedImportErrors(code, "src/modules/inicio/components/X.tsx")).toBe(0);
  });

  it("permite rutas relativas dentro del mismo módulo", async () => {
    const code = 'export { getHealth } from "../api";\n';
    expect(await restrictedImportErrors(code, "src/modules/salud/components/X.tsx")).toBe(0);
  });

  it("prohíbe importar internos de otro módulo", async () => {
    const code = 'export { getHealth } from "@/modules/salud/api";\n';
    expect(await restrictedImportErrors(code, "src/modules/inicio/components/X.tsx")).toBe(1);
  });

  it("prohíbe salir del módulo con rutas relativas", async () => {
    const code = 'export { getHealth } from "../../salud/api";\n';
    expect(await restrictedImportErrors(code, "src/modules/inicio/components/X.tsx")).toBe(1);
  });

  it("prohíbe que shared dependa de modules", async () => {
    const code = 'export { MODULES } from "@/modules/registry";\n';
    expect(await restrictedImportErrors(code, "src/shared/layout/X.tsx")).toBe(1);
  });

  it("prohíbe importar rutas de src/app", async () => {
    const code = 'export { default } from "@/app/page";\n';
    expect(await restrictedImportErrors(code, "src/modules/inicio/X.ts")).toBe(1);
  });
});
