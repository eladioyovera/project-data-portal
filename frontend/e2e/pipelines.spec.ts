import { expect, test } from "@playwright/test";

import { loginAs } from "./helpers";

/** RF-04 a RF-07: semáforo, historial, lanzar pipeline y ver su estado final. */

test("el semáforo muestra los tres colores", async ({ page }) => {
  await loginAs(page, "ingeniero", "/pipelines");
  const table = page.getByTestId("pipelines-table");
  await expect(table).toBeVisible();
  await expect(page.getByTestId("pipeline-pl_sgp_usuarios")).toHaveAttribute("data-status", "ok");
  await expect(page.getByTestId("pipeline-pl_excel_linea_base")).toHaveAttribute(
    "data-status",
    "warning",
  );
  await expect(page.getByTestId("pipeline-pl_drive_emprendimientos")).toHaveAttribute(
    "data-status",
    "error",
  );
});

test("lanzar un pipeline y ver su estado final (RF-06, RF-07)", async ({ page }) => {
  await loginAs(page, "ingeniero", "/pipelines");
  await page.getByRole("link", { name: "SGP - Usuarios y hogares" }).click();
  await expect(page.getByTestId("runs-table")).toBeVisible();
  await page.getByRole("button", { name: "Ejecutar ahora" }).click();

  await expect(page).toHaveURL(/\/pipelines\/pl_sgp_usuarios\/ejecuciones\//);
  await expect(page.getByTestId("run-launched")).toBeVisible();
  // La página se refresca sola hasta que la ejecución simulada termina.
  await expect(page.getByTestId("run-status")).toHaveAttribute("data-status", "succeeded", {
    timeout: 30_000,
  });
});

test("una ejecución fallida muestra actividad y mensaje (RF-07)", async ({ page }) => {
  await loginAs(page, "admin", "/pipelines/pl_drive_emprendimientos");
  await page.getByTestId("runs-table").getByRole("link", { name: "Ver" }).first().click();
  await expect(page.getByTestId("run-status")).toHaveAttribute("data-status", "failed");
  await expect(page.getByTestId("run-error")).toContainText("Actividad");
});

test("el analista ve el semáforo pero no el detalle ni la ejecución", async ({ page }) => {
  await loginAs(page, "analista", "/pipelines");
  await expect(page.getByTestId("pipelines-table")).toBeVisible();
  await expect(page.getByTestId("pipelines-table").getByRole("link")).toHaveCount(0);
  await page.goto("/pipelines/pl_sgp_usuarios");
  await expect(page.getByRole("heading", { name: "Acceso restringido" })).toBeVisible();
  await expect(page.getByRole("button", { name: "Ejecutar ahora" })).toHaveCount(0);
});
