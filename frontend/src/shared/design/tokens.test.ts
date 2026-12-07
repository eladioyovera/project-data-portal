import { readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative } from "node:path";

import { describe, expect, it } from "vitest";

/**
 * ADR-0018: «un color que no está en el manual no existe». Todo color hexadecimal del código
 * del frontend debe estar declarado en tokens.css, que reproduce la paleta del manual ARKMAPIX.
 */
const SRC = join(__dirname, "..", "..");
const TOKENS = join(__dirname, "tokens.css");
const HEX = /#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b/g;

function files(dir: string): string[] {
  return readdirSync(dir).flatMap((name) => {
    const path = join(dir, name);
    if (statSync(path).isDirectory()) return files(path);
    return /\.(css|tsx?|svg)$/.test(name) && !name.endsWith(".test.ts") ? [path] : [];
  });
}

const palette = new Set(
  (readFileSync(TOKENS, "utf8").match(HEX) ?? []).map((h) => h.toLowerCase()),
);

describe("tokens de diseño (ADR-0018)", () => {
  it("la paleta del manual está completa", () => {
    for (const hex of ["#0e3b3e", "#0a2426", "#103235", "#f4f1ea", "#b87333", "#d99a4e"]) {
      expect(palette).toContain(hex);
    }
  });

  it("no hay colores fuera de la paleta", () => {
    const stray = files(SRC)
      .filter((f) => f !== TOKENS)
      .flatMap((f) =>
        (readFileSync(f, "utf8").match(HEX) ?? [])
          .filter((h) => !palette.has(h.toLowerCase()))
          .map((h) => `${relative(SRC, f)}: ${h}`),
      );
    expect(stray).toEqual([]);
  });

  it("solo pesos tipográficos 400 y 500", () => {
    const heavy = files(SRC)
      .filter((f) => f.endsWith(".css"))
      .flatMap((f) =>
        (readFileSync(f, "utf8").match(/font-weight:\s*(\d+|bold)/g) ?? [])
          .filter((w) => !/400|500/.test(w))
          .map((w) => `${relative(SRC, f)}: ${w}`),
      );
    expect(heavy).toEqual([]);
  });
});
