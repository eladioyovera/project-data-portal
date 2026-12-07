import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";

import { loginAs } from "./helpers";

/** RNF-29: WCAG 2.1 AA (contraste incluido) en las pantallas con la identidad de Dark (ADR-0018). */
async function expectNoViolations(page: Page) {
  // Next transmite los metadatos en streaming: esperar al <title> antes de analizar.
  await expect(page).toHaveTitle(/\S/);
  const results = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"])
    .analyze();
  const summary = results.violations.map(
    (v) => `${v.id}: ${v.nodes.map((n) => n.target.join(" ")).join(", ")}`,
  );
  expect(summary).toEqual([]);
}

test("login", async ({ page }) => {
  await page.goto("/login");
  await page.getByTestId("login-admin").waitFor();
  await expectNoViolations(page);
});

test("inicio", async ({ page }) => {
  await loginAs(page, "admin");
  await page.getByRole("heading", { name: "Estado de la plataforma" }).waitFor();
  await expectNoViolations(page);
});

test("semáforo de pipelines", async ({ page }) => {
  await loginAs(page, "ingeniero", "/pipelines");
  await page.getByTestId("pipelines-table").waitFor();
  await expectNoViolations(page);
});

test("detalle de pipeline y ejecución fallida", async ({ page }) => {
  await loginAs(page, "admin", "/pipelines/pl_drive_emprendimientos");
  await page.getByTestId("runs-table").waitFor();
  await expectNoViolations(page);
  await page.getByTestId("runs-table").getByRole("link", { name: "Ver" }).first().click();
  await page.getByTestId("run-error").waitFor();
  await expectNoViolations(page);
});

test("calidad: pruebas, métricas y duplicados revelados", async ({ page }) => {
  await loginAs(page, "ingeniero", "/calidad");
  await page.getByTestId("tests-table").waitFor();
  await expectNoViolations(page);
  await page.goto("/calidad/metricas");
  await page.getByTestId("metrics-table").waitFor();
  await expectNoViolations(page);
  await page.goto("/calidad/duplicados?revelar=1");
  await page.getByTestId("duplicates-table").waitFor();
  await expectNoViolations(page);
});

test("catálogo: árbol y tabla con linaje", async ({ page }) => {
  await loginAs(page, "analista", "/catalogo");
  await page.getByTestId("catalog-tree").waitFor();
  await expectNoViolations(page);
  await page.goto("/catalogo/foncodes_dev.silver.dim_persona");
  await page.getByTestId("lineage-graph").waitFor();
  await expectNoViolations(page);
});

test("tableros, indicadores y auditoría", async ({ page }) => {
  await loginAs(page, "admin", "/tableros/clasificacion-emprendimientos");
  await page.getByTestId("cross-table").waitFor();
  await expectNoViolations(page);
  await page.goto("/tableros/resultados-portafolio");
  await page.getByTestId("variables-table").waitFor();
  await expectNoViolations(page);
  await page.goto("/tableros/indicadores");
  await page.getByTestId("indicadores-operativo").waitFor();
  await expectNoViolations(page);
  await page.goto("/auditoria");
  await page.getByTestId("audit-table").waitFor();
  await expectNoViolations(page);
});
