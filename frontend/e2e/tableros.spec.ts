import { readFile } from "node:fs/promises";

import { expect, test } from "@playwright/test";

import { loginAs } from "./helpers";

/** Criterio de la fase 5 (H1): un directivo abre ambos tableros y un analista exporta. */
test("directivo abre ambos tableros (RF-17, RF-18, RF-19)", async ({ page }) => {
  await loginAs(page, "directivo", "/tableros");
  const list = page.getByTestId("dashboard-list");
  await list.getByRole("link", { name: "Clasificación de emprendimientos" }).click();
  await expect(page.getByTestId("demo-notice")).toBeVisible();
  await expect(page.getByTestId("total-emprendimientos")).toContainText("emprendimientos");
  await expect(page.getByTestId("cross-table")).toBeVisible();

  await page.getByRole("link", { name: "← Tableros" }).click();
  await page.getByRole("link", { name: "Línea base y salida por portafolio" }).click();
  await expect(page.getByTestId("variables-table").getByRole("row")).not.toHaveCount(1);
});

test("los filtros cambian la vista (RF-18)", async ({ page }) => {
  await loginAs(page, "analista", "/tableros/clasificacion-emprendimientos");
  const total = page.getByTestId("total-emprendimientos");
  const before = await total.innerText();
  await page.getByLabel("Portafolio").selectOption("2024");
  await page.getByLabel("Región").selectOption("CUSCO");
  await page.getByRole("button", { name: "Aplicar filtros" }).click();
  await expect(page).toHaveURL(/portafolio=2024.*departamento=CUSCO/);
  await expect(total).not.toHaveText(before);
});

test("analista exporta a Excel con los filtros y queda auditado (RF-21, RF-23)", async ({
  page,
}) => {
  await loginAs(page, "analista", "/tableros/clasificacion-emprendimientos?portafolio=2024");
  const download = page.waitForEvent("download");
  await page.getByRole("button", { name: "Exportar a Excel" }).click();
  const file = await download;
  expect(file.suggestedFilename()).toMatch(/^dark-clasificacion-\d{8}-\d{4}\.xlsx$/);
  const bytes = await readFile((await file.path())!);
  expect(bytes.subarray(0, 2).toString()).toBe("PK"); // un .xlsx es un ZIP

  // El auditor ve la exportación en el registro.
  await page.context().clearCookies();
  await loginAs(page, "auditor", "/auditoria?action=report.export");
  const row = page.getByTestId("audit-table").locator('[data-action="report.export"]').first();
  await expect(row).toContainText("analista@example.org");
  await expect(row).toContainText("portafolio");
});

test("indicadores con fórmula, fuente y periodicidad (RF-20)", async ({ page }) => {
  await loginAs(page, "directivo", "/tableros/indicadores");
  const io1 = page.getByTestId("indicador-IO-01");
  await expect(io1).toContainText("Avance financiero");
  await expect(io1).toContainText("Mensual");
  await expect(page.getByTestId("indicadores-resultado")).toBeVisible();
});

test("el ingeniero de datos ve tableros pero no exporta (RF-21)", async ({ page }) => {
  await loginAs(page, "ingeniero", "/tableros/resultados-portafolio");
  await expect(page.getByTestId("variables-table")).toBeVisible();
  await expect(page.getByRole("button", { name: "Exportar a Excel" })).toHaveCount(0);
});
