import { test, expect } from "@playwright/test";

const API = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
const WEB = process.env.PLAYWRIGHT_BASE_URL || "http://127.0.0.1:3000";

test.describe("KnowRise L13 water reuse", () => {
  test("API L13 cases 3/10/15 + register", async ({ request }) => {
    const c = await request.get(`${API}/api/l13/cases`);
    expect(c.ok()).toBeTruthy();
    const cases = await c.json();
    expect(cases.cases.map((x: { id: string }) => x.id)).toEqual([
      "c_hoy_3",
      "c_pasar_10",
      "c_pasar_15",
    ]);

    const d = await request.post(`${API}/api/l13/demo`, { data: { case_id: "c_pasar_10" } });
    expect(d.ok()).toBeTruthy();
    const body = await d.json();
    expect(body.kpi.meets_pilot_10pct).toBeTruthy();
    expect(body.kpi.reuse_pct).toBeGreaterThanOrEqual(9.5);
    expect(body.cost_context.canon_usd_per_m3_vigente).toBe(4.5);

    const reg = await request.post(`${API}/api/l13/register`, {
      data: {
        case_id: "c_pasar_10",
        accepted: true,
        operator_note: "e2e accept",
        assignments: (body.plan_view || body.plan).assignments.slice(0, 2),
      },
    });
    expect(reg.ok()).toBeTruthy();
    expect((await reg.json()).persisted).toBeTruthy();
  });

  test("UI pitch + L13 10% + register", async ({ page }) => {
    await page.goto(WEB, { waitUntil: "domcontentloaded" });
    await expect(page.getByTestId("knowrise-pitch")).toBeVisible({ timeout: 25000 });
    await expect(page.getByTestId("l13-demo")).toBeVisible({ timeout: 20000 });
    await expect(page.getByTestId("logirise-sources-grid")).toBeVisible({ timeout: 30000 });
    await expect(page.getByTestId("logirise-source-adjunto_iv")).toBeVisible();
    await expect(page.getByTestId("logirise-source-precio_gasoil_surtidor")).toBeVisible();
    await expect(page.getByTestId("logirise-source-osrm_routing")).toBeVisible();
    await expect(page.getByTestId("l13-canon-banner")).toBeVisible();
    await expect(page.getByTestId("l13-flow-trail")).toBeVisible({ timeout: 30000 });
    await expect(page.getByTestId("l13-improvement")).toContainText("mejora", { timeout: 15000 });
    await expect(page.getByTestId("l13-kpi")).toContainText("%");
    await page.getByTestId("l13-accept").click();
    await expect(page.getByTestId("l13-reg-ok")).toBeVisible({ timeout: 15000 });
  });
});
