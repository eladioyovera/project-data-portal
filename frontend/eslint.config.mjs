import { defineConfig, globalIgnores } from "eslint/config";
import nextVitals from "eslint-config-next/core-web-vitals";
import nextTs from "eslint-config-next/typescript";

/**
 * Fronteras entre módulos (ADR-0011, RNF-23).
 *
 * - Otro módulo solo se importa por su API pública: `@/modules/<id>` (su index.ts).
 * - Dentro de un módulo se usan rutas relativas que no salen del módulo.
 * - `src/shared` no depende de `src/modules` ni de `src/app`.
 * - Nadie fuera de `src/app` importa rutas de `src/app`.
 */
const DEEP_MODULE_IMPORT = {
  regex: "^@/modules/[^/]+/.+",
  message: "Importa otro módulo solo por su API pública: '@/modules/<id>' (ADR-0011).",
};
const APP_IMPORT = {
  regex: "^@/app(/|$)",
  message: "src/app solo contiene rutas; no se importa desde otras capas (ADR-0011).",
};
const MODULES_IMPORT = {
  regex: "^@/modules(/|$)",
  message: "src/shared no puede depender de src/modules (ADR-0011).",
};

/** Para un archivo a profundidad `depth` dentro de src/modules/<id>/, prohíbe salir del módulo. */
function escapeModule(depth) {
  return {
    regex: `^${"\\.\\./".repeat(depth)}`,
    message: "Una ruta relativa no puede salir del módulo; usa '@/modules/<id>' (ADR-0011).",
  };
}

const restricted = (...patterns) => ({
  "no-restricted-imports": ["error", { patterns: patterns.map((p) => ({ ...p })) }],
});

const moduleDepthRules = [1, 2, 3, 4, 5].map((depth) => ({
  files: [`src/modules/*/${"*/".repeat(depth - 1)}*.{ts,tsx}`],
  rules: restricted(DEEP_MODULE_IMPORT, APP_IMPORT, escapeModule(depth)),
}));

const eslintConfig = defineConfig([
  ...nextVitals,
  ...nextTs,
  { files: ["src/**/*.{ts,tsx}"], rules: restricted(DEEP_MODULE_IMPORT, APP_IMPORT) },
  // Archivos sueltos de src/modules (registry.ts, types.ts)
  { files: ["src/modules/*.{ts,tsx}"], rules: restricted(DEEP_MODULE_IMPORT, APP_IMPORT) },
  ...moduleDepthRules,
  {
    files: ["src/shared/**/*.{ts,tsx}"],
    rules: restricted(DEEP_MODULE_IMPORT, APP_IMPORT, MODULES_IMPORT),
  },
  globalIgnores([".next/**", "out/**", "build/**", "next-env.d.ts"]),
]);

export default eslintConfig;
