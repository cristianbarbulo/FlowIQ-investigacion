import { test, expect } from "@playwright/test";

const WEB = process.env.PLAYWRIGHT_BASE_URL || "http://127.0.0.1:3000";

test.describe("UX casos L17 (reemplazo perfiles lab)", () => {
  test("caso abstención c5 visible y corre motor", async ({ page }) => {
    await page.goto(WEB, { waitUntil: "domcontentloaded" });
    await expect(page.getByTestId("l17-demo")).toBeVisible({ timeout: 25000 });
    await page.getByTestId("l17-case-c5_sin_mejora").click();
    await expect(page.getByTestId("l17-option-a")).toBeVisible({ timeout: 120000 });
    await expect(page.getByTestId("l17-engine")).toBeVisible();
  });
});
