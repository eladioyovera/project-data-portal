import { expect, test } from "@playwright/test";

import { loginAs } from "./helpers";

/** RF-09, RF-10, RF-11 sobre el DuckDB que construye el servicio dbt de compose. */
test("resultados de dbt de la última ejecución y filtro por estado (RF-09)", async ({ page }) => {
  await loginAs(page, "analista", "/calidad");
  const table = page.getByTestId("tests-table");
  await expect(table).toBeVisible();
  await expect(table.getByRole("row")).not.toHaveCount(1);
  await page.getByLabel("Estado").selectOption("warn");
  await page.getByRole("button", { name: "Filtrar" }).click();
  await expect(page).toHaveURL(/status=warn/);
  await expect(table.locator("[data-tone]").first()).toHaveAttribute("data-tone", "warning");
  // El analista no ve la pestaña de duplicados.
  await expect(page.getByRole("link", { name: "Duplicados" })).toHaveCount(0);
});

test("métricas por tabla con tendencia (RF-10)", async ({ page }) => {
  await loginAs(page, "analista", "/calidad/metricas");
  const table = page.getByTestId("metrics-table");
  await expect(table.getByText("sgp_usuarios")).toBeVisible();
  await expect(table.getByRole("img", { name: /Completitud de sgp_usuarios/ })).toBeVisible();
});

test("duplicados enmascarados; el ingeniero los revela y queda auditado (RF-11)", async ({
  page,
}) => {
  await loginAs(page, "ingeniero", "/calidad/duplicados");
  const table = page.getByTestId("duplicates-table");
  await expect(table).toBeVisible();
  await expect(table.getByText(/•••/).first()).toBeVisible();

  await page.getByRole("button", { name: "Mostrar datos personales" }).click();
  await expect(page.getByRole("status")).toContainText("registrada en la auditoría");
  await expect(table.getByText(/•••/)).toHaveCount(0);

  await page.getByRole("link", { name: "Volver a enmascarar" }).click();
  await expect(table.getByText(/•••/).first()).toBeVisible();
});

test("el administrador ve duplicados enmascarados sin opción de revelar (ADR-0020)", async ({
  page,
}) => {
  await loginAs(page, "admin", "/calidad/duplicados");
  await expect(page.getByTestId("duplicates-table").getByText(/•••/).first()).toBeVisible();
  await expect(page.getByRole("button", { name: "Mostrar datos personales" })).toHaveCount(0);
});

test("el analista no accede a duplicados", async ({ page }) => {
  await loginAs(page, "analista", "/calidad/duplicados");
  await expect(page.getByRole("heading", { name: "Acceso restringido" })).toBeVisible();
  await expect(page.getByTestId("duplicates-table")).toHaveCount(0);
});
