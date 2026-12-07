import { test, expect } from "@playwright/test";

const API = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
const WEB = process.env.PLAYWRIGHT_BASE_URL || "http://127.0.0.1:3000";

test.describe("UX caso único — datos directos", () => {
  test.beforeEach(async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto(WEB, { waitUntil: "networkidle" });
    await expect(page.getByTestId("case-workbench")).toBeVisible({ timeout: 25000 });
  });

  test("pantalla muestra guía, params y KPIs", async ({ page }) => {
    await expect(page.getByTestId("flow-guide")).toContainText("datos directos");
    await expect(page.getByTestId("case-params")).toBeVisible();
    await expect(page.getByTestId("case-evaluate")).toBeVisible();
    await expect(page.locator("body")).toContainText("Beneficio neto evaluado");
    await expect(page.locator("body")).toContainText("Inteligencia colectiva");
  });

  test("evaluar noche 1.15 vs 4 cambia neto y costo", async ({ page }) => {
    const wb = page.getByTestId("case-workbench");
    await wb.getByTestId("profile-sim_continuity").check();
    await wb.getByTestId("case-day-h").fill("0.5");
    await wb.getByTestId("case-night-h").fill("1.15");
    await wb.getByTestId("case-evaluate").click();
    await expect(wb.getByTestId("case-results")).toBeVisible({ timeout: 120000 });
    const net1 = await wb.getByTestId("result-net").innerText();
    const cost1 = await wb.getByTestId("result-cost").innerText();

    await wb.getByTestId("case-day-h").fill("0.5");
    await wb.getByTestId("case-night-h").fill("4");
    await wb.getByTestId("case-evaluate").click();
    await expect(wb.getByTestId("case-results")).toBeVisible({ timeout: 120000 });
    await expect(wb.getByTestId("result-net")).not.toHaveText(net1, { timeout: 120000 });
    const net2 = await wb.getByTestId("result-net").innerText();
    const cost2 = await wb.getByTestId("result-cost").innerText();

    expect(net1).not.toEqual(net2);
    expect(cost1).not.toEqual(cost2);
  });

  test("posiciones y escalón editables y evalúan", async ({ page }) => {
    const wb = page.getByTestId("case-workbench");
    await wb.getByTestId("case-positions").fill("1");
    await wb.getByTestId("case-stagger").fill("1");
    await wb.getByTestId("case-safety").fill("2");
    await wb.getByTestId("case-crew-on").check();
    await wb.getByTestId("case-evaluate").click();
    await expect(wb.getByTestId("case-results")).toBeVisible({ timeout: 120000 });
    await expect(wb.getByTestId("case-results")).toContainText("OR-Tools");
  });

  test("escenarios B y C evalúan", async ({ page }) => {
    await page.getByRole("button", { name: "B · Incompatible" }).click();
    await expect(page.getByTestId("case-workbench")).toBeVisible({ timeout: 20000 });
    await page.getByTestId("case-evaluate").click();
    await expect(page.getByTestId("case-results")).toBeVisible({ timeout: 120000 });

    await page.getByRole("button", { name: "C · Sin mejora" }).click();
    await expect(page.getByTestId("case-workbench")).toBeVisible({ timeout: 20000 });
    await page.getByTestId("case-evaluate").click();
    await expect(page.getByTestId("case-results")).toBeVisible({ timeout: 120000 });
  });

  test("API noche 1.15 vs 4 y palancas difieren", async ({ request }) => {
    const a = await request.post(`${API}/api/evaluations`, {
      data: { scenario_id: "A_mejora", unload_h: 0.5, unload_night_h: 1.15 },
    });
    const b = await request.post(`${API}/api/evaluations`, {
      data: {
        scenario_id: "A_mejora",
        unload_h: 0.5,
        unload_night_h: 4,
        discharge_positions: 1,
        stagger_min_gap_h: 1,
      },
    });
    expect(a.ok()).toBeTruthy();
    expect(b.ok()).toBeTruthy();
    const ja = await a.json();
    const jb = await b.json();
    expect(ja.after.cost_prospective_usd).not.toEqual(jb.after.cost_prospective_usd);
    expect(ja.economics.net_benefit).not.toEqual(jb.economics.net_benefit);
  });

  test("sin overflow 1280", async ({ page }) => {
    await page.setViewportSize({ width: 1280, height: 800 });
    await page.goto(WEB, { waitUntil: "domcontentloaded" });
    await expect(page.getByTestId("case-workbench")).toBeVisible({ timeout: 25000 });
    const scrollWidth = await page.evaluate(() => document.documentElement.scrollWidth);
    const clientWidth = await page.evaluate(() => document.documentElement.clientWidth);
    expect(scrollWidth).toBeLessThanOrEqual(clientWidth + 2);
  });
});
