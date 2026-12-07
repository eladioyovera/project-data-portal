import { expect, test, type Page } from "@playwright/test";

import { loginAs } from "./helpers";

/** RF-01, RF-02, RF-03: login simulado, menú por rol y acceso denegado. */

async function navItems(page: Page): Promise<string[]> {
  const nav = page.getByTestId("module-nav");
  await expect(nav).toBeVisible();
  return nav.getByRole("link").allTextContents();
}

const MATRIX: Record<string, { name: string; modules: string[] }> = {
  admin: {
    name: "Ana Administradora",
    modules: [
      "Inicio",
      "Pipelines",
      "Calidad",
      "Catálogo",
      "Tableros",
      "Auditoría",
      "Administración",
    ],
  },
  ingeniero: {
    name: "Iván Ingeniero de Datos",
    modules: ["Inicio", "Pipelines", "Calidad", "Catálogo", "Tableros"],
  },
  analista: {
    name: "Alicia Analista",
    modules: ["Inicio", "Pipelines", "Calidad", "Catálogo", "Tableros"],
  },
  directivo: { name: "Diego Directivo", modules: ["Inicio", "Tableros"] },
  auditor: { name: "Aurora Auditora", modules: ["Inicio", "Catálogo", "Tableros", "Auditoría"] },
};

test("sin sesión redirige a /login conservando el destino", async ({ page }) => {
  await page.goto("/pipelines");
  await expect(page).toHaveURL(/\/login\?returnTo=%2Fpipelines/);
});

for (const [user, { name, modules }] of Object.entries(MATRIX)) {
  test(`${user} ve únicamente sus módulos`, async ({ page }) => {
    await loginAs(page, user);
    await expect(page.getByTestId("user-name")).toHaveText(name);
    expect(await navItems(page)).toEqual(modules);
  });
}

test("tras el login vuelve a la página solicitada", async ({ page }) => {
  await loginAs(page, "ingeniero", "/pipelines");
  await expect(page).toHaveURL(/\/pipelines$/);
  await expect(page.getByRole("heading", { level: 1, name: "Pipelines" })).toBeVisible();
});

test("acceso directo a un módulo no permitido muestra acceso restringido", async ({ page }) => {
  await loginAs(page, "directivo");
  await page.goto("/auditoria");
  await expect(page.getByRole("heading", { name: "Acceso restringido" })).toBeVisible();
});

test("usuario sin roles va a la página sin acceso", async ({ page }) => {
  await loginAs(page, "sin-rol");
  await expect(page).toHaveURL(/\/sin-acceso$/);
  await expect(page.getByRole("heading", { name: "Sin acceso a Dark" })).toBeVisible();
});

test("cerrar sesión borra la sesión", async ({ page }) => {
  await loginAs(page, "admin");
  await expect(page.getByTestId("user-name")).toBeVisible();
  await page.getByRole("button", { name: "Cerrar sesión" }).click();
  await expect(page).toHaveURL(/\/login$/);
  await page.goto("/");
  await expect(page).toHaveURL(/\/login/);
});

test("una cookie de sesión alterada no da acceso", async ({ page, context }) => {
  await context.addCookies([
    { name: "portal_session", value: "falsificada", url: "http://localhost:3000" },
  ]);
  await page.goto("/");
  await expect(page).toHaveURL(/\/login/);
});

test("la marca Dark de ARKMAPIX aparece en el login y en el portal (ADR-0018)", async ({
  page,
}) => {
  await page.goto("/login");
  await expect(page).toHaveTitle(/^Dark · /);
  await expect(page.getByTestId("brand-lockup")).toHaveText(/ARKMAPIX\s*Dark/);
  await page.getByTestId("login-analista").click();
  await expect(page).not.toHaveURL(/\/login/);
  await expect(page.getByRole("link", { name: /ARKMAPIX\s+Dark/ })).toHaveAttribute("href", "/");
  // El login queda oculto en el árbol (cacheComponents): se verifica el pie del portal.
  await expect(
    page.getByRole("navigation").getByText("Dark es un producto de ARKMAPIX"),
  ).toBeVisible();
});
