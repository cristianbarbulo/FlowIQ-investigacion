import { test, expect } from "@playwright/test";

const WEB = process.env.PLAYWRIGHT_BASE_URL || "http://127.0.0.1:3000";

test.describe("UX sensibilidad por problema", () => {
  test("c1 vs c2 cambian el caso activo y muestran motor", async ({ page }) => {
    await page.goto(WEB, { waitUntil: "domcontentloaded" });
    await expect(page.getByTestId("l17-demo")).toBeVisible({ timeout: 25000 });
    await expect(page.getByTestId("l17-option-a")).toBeVisible({ timeout: 90000 });

    await page.getByTestId("l17-case-c2_adelanto_12h").click();
    await expect(page.getByTestId("l17-option-a")).toBeVisible({ timeout: 120000 });
    await expect(page.getByTestId("l17-case-c2_adelanto_12h")).toHaveClass(/sky/);

    await page.getByTestId("l17-case-c1_pad_no_liberado").click();
    await expect(page.getByTestId("l17-option-a")).toBeVisible({ timeout: 120000 });
    await expect(page.getByTestId("l17-engine")).toBeVisible();
  });
});
