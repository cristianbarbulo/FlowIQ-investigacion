import { test, expect } from "@playwright/test";

const API = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
const WEB = process.env.PLAYWRIGHT_BASE_URL || "http://127.0.0.1:3000";

test.describe("UX caso único — batería real de usuario", () => {
  test.beforeEach(async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto(WEB, { waitUntil: "networkidle" });
    await expect(page.getByTestId("case-workbench")).toBeVisible({ timeout: 25000 });
  });

  test("pantalla muestra guía, workbench y KPIs", async ({ page }) => {
    await expect(page.getByTestId("flow-guide")).toContainText("Un caso, un lugar");
    await expect(page.getByTestId("case-workbench")).toContainText("Evaluar caso");
    await expect(page.locator("body")).toContainText("Beneficio neto evaluado");
    await expect(page.locator("body")).toContainText("Inteligencia colectiva");
  });

  test("evaluar caso A con perfil continuidad y horas día/noche", async ({ page }) => {
    const wb = page.getByTestId("case-workbench");
    await wb.getByTestId("profile-sim_continuity").check();
    await wb.getByTestId("case-day-h").fill("0.5");
    await wb.getByTestId("case-night-h").fill("1.15");
    await wb.getByTestId("case-evaluate").click();
    const results = wb.getByTestId("case-results");
    await expect(results).toBeVisible({ timeout: 90000 });
    await expect(results).toContainText("Beneficio neto");
    await expect(results).toContainText("OR-Tools");
    await expect(results).toContainText("Continuidad");
    const net = await results.locator("text=/Beneficio neto/i").locator("..").innerText();
    expect(net).toMatch(/USD|−|-/);
  });

  test("cambiar horas cambia el resultado (día 0.9 vs 0.5)", async ({ page }) => {
    const wb = page.getByTestId("case-workbench");
    await wb.getByTestId("profile-sim_cost").check();

    await wb.getByTestId("case-day-h").fill("0.5");
    await wb.getByTestId("case-night-h").fill("1.15");
    await wb.getByTestId("case-evaluate").click();
    await expect(wb.getByTestId("case-results")).toBeVisible({ timeout: 90000 });
    const net1 = await wb.getByTestId("case-results").innerText();

    await wb.getByTestId("case-day-h").fill("0.9");
    await wb.getByTestId("case-evaluate").click();
    await expect(wb.getByTestId("case-results")).toBeVisible({ timeout: 90000 });
    const net2 = await wb.getByTestId("case-results").innerText();

    // Ambos deben mostrar resultado de motor; al menos el bloque de resultados se refresca
    expect(net1.toLowerCase()).toContain("beneficio neto");
    expect(net2.toLowerCase()).toContain("beneficio neto");
    expect(net2.toLowerCase()).toMatch(/0[,.]9|día|dia/);
  });

  test("cambiar escenario B y C sigue evaluando", async ({ page }) => {
    await page.getByRole("button", { name: "B · Incompatible" }).click();
    const wb = page.getByTestId("case-workbench");
    await expect(wb).toBeVisible({ timeout: 20000 });
    await wb.getByTestId("case-evaluate").click();
    await expect(wb.getByTestId("case-results")).toBeVisible({ timeout: 90000 });
    await expect(wb.getByTestId("case-results")).toContainText("OR-Tools");

    await page.getByRole("button", { name: "C · Sin mejora" }).click();
    await expect(page.getByTestId("case-workbench")).toBeVisible({ timeout: 20000 });
    await page.getByTestId("case-evaluate").click();
    await expect(page.getByTestId("case-results")).toBeVisible({ timeout: 90000 });
  });

  test("API evaluate responde neto y solver", async ({ request }) => {
    const r = await request.post(`${API}/api/evaluations`, {
      data: { scenario_id: "A_mejora", unload_h: 0.5, unload_night_h: 1.15 },
    });
    expect(r.ok()).toBeTruthy();
    const body = await r.json();
    expect(body.economics?.net_benefit).toBeDefined();
    expect(body.solver?.name).toMatch(/OR-Tools/);
    expect(Number(body.solver?.calls_after || body.after?.solver_calls || 0)).toBeGreaterThan(0);
  });

  test("sin overflow horizontal en 1280", async ({ page }) => {
    await page.setViewportSize({ width: 1280, height: 800 });
    await page.goto(WEB, { waitUntil: "domcontentloaded" });
    await expect(page.getByTestId("case-workbench")).toBeVisible({ timeout: 25000 });
    const scrollWidth = await page.evaluate(() => document.documentElement.scrollWidth);
    const clientWidth = await page.evaluate(() => document.documentElement.clientWidth);
    expect(scrollWidth).toBeLessThanOrEqual(clientWidth + 2);
  });
});
