import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";

import { loginAs } from "./helpers";

/** RNF-29: WCAG 2.1 AA (contraste incluido) en las pantallas con la identidad de Dark (ADR-0018). */
async function expectNoViolations(page: Page) {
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
