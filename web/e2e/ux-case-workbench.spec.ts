import { test, expect } from "@playwright/test";

const WEB = process.env.PLAYWRIGHT_BASE_URL || "http://127.0.0.1:3000";

test.describe("UX L13 presentación", () => {
  test("solo 3 escenarios de reúso y propuesta visible", async ({ page }) => {
    await page.goto(WEB, { waitUntil: "domcontentloaded" });
    await expect(page.getByTestId("l13-demo")).toBeVisible({ timeout: 25000 });
    await expect(page.getByTestId("l13-case-c_hoy_3")).toBeVisible();
    await expect(page.getByTestId("l13-case-c_pasar_10")).toBeVisible();
    await expect(page.getByTestId("l13-case-c_pasar_15")).toBeVisible();
    await expect(page.getByTestId("l13-flow-trail")).toBeVisible({ timeout: 30000 });
    await expect(page.getByTestId("l13-improvement")).toBeVisible();
    await expect(page.getByTestId("l13-canon-banner")).toContainText("Canon");
  });
});
