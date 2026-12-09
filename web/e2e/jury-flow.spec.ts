import { test, expect } from "@playwright/test";

const API = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
const WEB = process.env.PLAYWRIGHT_BASE_URL || "http://127.0.0.1:3000";

test.describe("FlowIQ jury flow", () => {
  test("API health, research final, memory", async ({ request }) => {
    const h = await request.get(`${API}/api/health`);
    expect(h.ok()).toBeTruthy();
    const c = await request.get(`${API}/api/criteria/compare/C_sin_mejora`);
    expect(c.ok()).toBeTruthy();
    const body = await c.json();
    expect(body.runs.length).toBeGreaterThan(1);
    const f = await request.get(`${API}/api/research/final`);
    expect(f.ok()).toBeTruthy();
  });

  test("single screen 1440 and 1280 shows LogiRise flow", async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto(WEB, { waitUntil: "domcontentloaded" });
    await expect(page.locator("body")).toContainText("KnowRise", { timeout: 20000 });
    await expect(page.getByTestId("knowrise-pitch")).toBeVisible();

    await expect(page.getByTestId("logirise-flow")).toBeVisible({ timeout: 20000 });
    await expect(page.getByTestId("logirise-step-1")).toBeVisible({ timeout: 10000 });
    await expect(page.getByTestId("logirise-early-warning")).toBeVisible({ timeout: 10000 });
    await page.setViewportSize({ width: 1280, height: 800 });
    await expect(page.getByTestId("logirise-flow")).toBeVisible();
    const scrollWidth = await page.evaluate(() => document.documentElement.scrollWidth);
    const clientWidth = await page.evaluate(() => document.documentElement.clientWidth);
    expect(scrollWidth).toBeLessThanOrEqual(clientWidth + 2);
  });

  test("scenario C precomputed says no unjustified change", async ({ request }) => {
    const r = await request.get(`${API}/api/scenarios/C_sin_mejora`);
    expect(r.ok()).toBeTruthy();
    const s = await r.json();
    expect(["none", "adequate", "insufficient"]).toContain(s.opportunity.classification);
  });
});
