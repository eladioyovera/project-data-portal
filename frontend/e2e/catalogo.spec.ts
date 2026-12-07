import { expect, test } from "@playwright/test";

import { loginAs } from "./helpers";

/** Criterio de la fase 4: un analista navega el catálogo, ve el linaje de un indicador y no
 * puede ver columnas sensibles (RF-13, RF-14, RF-16). */
test("analista: catálogo → indicador → linaje, columnas sensibles restringidas", async ({
  page,
}) => {
  await loginAs(page, "analista", "/catalogo");
  const tree = page.getByTestId("catalog-tree");
  await expect(tree.getByText("bronze", { exact: true })).toBeVisible();
  await tree.getByRole("link", { name: "mart_resultados_portafolio" }).click();

  await expect(page.getByRole("heading", { level: 1 })).toHaveText("mart_resultados_portafolio");
  const graph = page.getByTestId("lineage-graph");
  await expect(graph).toBeVisible();
  // Desde el linaje se navega aguas arriba hasta la fuente.
  await page.getByRole("link", { name: "silver.fact_linea_base" }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("fact_linea_base");
  await page
    .getByRole("link", { name: /^bronze\./ })
    .first()
    .click();
  // Next conserva ocultas las páginas visitadas: solo cuenta lo visible.
  await expect(page.getByText(/^foncodes_dev\.bronze$/)).toBeVisible();

  await page.goto("/catalogo/foncodes_dev.silver.dim_persona");
  await expect(page.getByTestId("restricted-notice")).toBeVisible();
  const row = page.getByTestId("columns-table").getByRole("row", { name: /nombre_completo/ });
  await expect(row.getByText("Sensible")).toBeVisible();
  await expect(row.getByText("Restringida")).toBeVisible();
});

test("ingeniero de datos ve las etiquetas sin restricción (RF-16)", async ({ page }) => {
  await loginAs(page, "ingeniero", "/catalogo/foncodes_dev.silver.dim_persona");
  await expect(page.getByTestId("columns-table")).toBeVisible();
  await expect(page.getByTestId("restricted-notice")).toHaveCount(0);
  await expect(page.getByText("Restringida")).toHaveCount(0);
});

test("búsqueda por columna (RF-15)", async ({ page }) => {
  await loginAs(page, "auditor", "/catalogo");
  await page.getByRole("searchbox").fill("nivel_avance");
  await page.getByRole("button", { name: "Buscar" }).click();
  const results = page.getByTestId("search-results");
  await expect(results.getByRole("link", { name: "silver.dim_emprendimiento" })).toBeVisible();
});

test("viewer no accede al catálogo", async ({ page }) => {
  await loginAs(page, "directivo", "/catalogo");
  await expect(page.getByRole("heading", { name: "Acceso restringido" })).toBeVisible();
});
