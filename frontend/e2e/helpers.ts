import { expect, type Page } from "@playwright/test";

/** Inicia sesión con un usuario simulado (AUTH_MODE=mock). */
export async function loginAs(page: Page, user: string, returnTo?: string) {
  await page.goto(returnTo ?? "/");
  await expect(page).toHaveURL(/\/login/);
  await page.getByTestId(`login-${user}`).click();
  // La Server Action fija la cookie y redirige: esperar a salir de /login.
  await expect(page).not.toHaveURL(/\/login/);
}
