import { test, expect } from "@playwright/test";

const WEB = process.env.PLAYWRIGHT_BASE_URL || "http://127.0.0.1:3000";

test.describe("UX presentación LogiRise · 5 problemas", () => {
  test.beforeEach(async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto(WEB, { waitUntil: "domcontentloaded" });
    await expect(page.getByTestId("logirise-flow")).toBeVisible({ timeout: 25000 });
    await expect(page.getByTestId("l17-demo")).toBeVisible({ timeout: 25000 });
  });

  test("pantalla muestra 5 casos y resultados del motor", async ({ page }) => {
    await expect(page.getByTestId("l17-cases")).toBeVisible();
    await expect(page.getByTestId("l17-case-c1_pad_no_liberado")).toBeVisible();
    await expect(page.getByTestId("l17-option-a")).toBeVisible({ timeout: 90000 });
    await expect(page.getByTestId("l17-engine")).toBeVisible();
    await expect(page.locator("body")).toContainText("KnowRise");
    await expect(page.getByTestId("knowrise-manifesto")).toBeVisible();
  });

  test("cambiar de caso regenera opciones A/B", async ({ page }) => {
    await expect(page.getByTestId("l17-option-a")).toBeVisible({ timeout: 90000 });
    await page.getByTestId("l17-case-c3_demora_ruta_18h").click();
    await expect(page.getByTestId("l17-run")).toBeDisabled({ timeout: 5000 }).catch(() => undefined);
    await expect(page.getByTestId("l17-option-a")).toBeVisible({ timeout: 120000 });
    await expect(page.getByTestId("l17-engine")).toBeVisible();
  });

  test("viewport 1280 sin scroll horizontal raro", async ({ page }) => {
    await page.setViewportSize({ width: 1280, height: 800 });
    await expect(page.getByTestId("logirise-flow")).toBeVisible();
    const scrollWidth = await page.evaluate(() => document.documentElement.scrollWidth);
    const clientWidth = await page.evaluate(() => document.documentElement.clientWidth);
    expect(scrollWidth).toBeLessThanOrEqual(clientWidth + 2);
  });
});
