import { expect, test } from "@playwright/test";

import { loginAs } from "./helpers";

/** RF-23: el auditor filtra el registro; otros roles no acceden. */
test("auditor filtra por acción y usuario", async ({ page }) => {
  await loginAs(page, "auditor", "/auditoria");
  const table = page.getByTestId("audit-table");
  await expect(table.locator('[data-action="auth.login"]').first()).toBeVisible();
  await page.getByLabel("Acción").selectOption("auth.login");
  await page.getByLabel("Usuario (correo)").fill("auditor@example.org");
  await page.getByRole("button", { name: "Filtrar" }).click();
  await expect(page).toHaveURL(/action=auth\.login/);
  const rows = table.locator("tbody tr");
  await expect(rows.first()).toContainText("auditor@example.org");
  for (const action of await rows.evaluateAll((trs) =>
    trs.map((tr) => tr.getAttribute("data-action")),
  )) {
    expect(action).toBe("auth.login");
  }
});

test("el analista no accede a la auditoría", async ({ page }) => {
  await loginAs(page, "analista", "/auditoria");
  await expect(page.getByRole("heading", { name: "Acceso restringido" })).toBeVisible();
});
