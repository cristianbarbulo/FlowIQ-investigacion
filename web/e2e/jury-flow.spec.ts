import { test, expect } from "@playwright/test";

const API = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
const WEB = process.env.PLAYWRIGHT_BASE_URL || "http://127.0.0.1:3000";

test.describe("KnowRise jury flow L13", () => {
  test("API health + L13", async ({ request }) => {
    const h = await request.get(`${API}/api/health`);
    expect(h.ok()).toBeTruthy();
    const body = await h.json();
    expect(body.product).toBe("KnowRise");
    const d = await request.get(`${API}/api/l13/demo?case_id=c1_balance_10`);
    expect(d.ok()).toBeTruthy();
  });

  test("single screen shows KnowRise L13", async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto(WEB, { waitUntil: "domcontentloaded" });
    await expect(page.locator("body")).toContainText("KnowRise", { timeout: 20000 });
    await expect(page.getByTestId("knowrise-pitch")).toBeVisible();
    await expect(page.getByTestId("l13-demo")).toBeVisible({ timeout: 20000 });
    await expect(page.getByTestId("l13-kpi")).toBeVisible({ timeout: 30000 });
    await page.setViewportSize({ width: 1280, height: 800 });
    await expect(page.getByTestId("l13-demo")).toBeVisible();
  });
});
