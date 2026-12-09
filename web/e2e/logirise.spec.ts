import { test, expect } from "@playwright/test";

const API = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
const WEB = process.env.PLAYWRIGHT_BASE_URL || "http://127.0.0.1:3000";

test.describe("LogiRise knowledge flow", () => {
  test("API flow + early warning", async ({ request }) => {
    const w = await request.get(`${API}/api/logirise/early-warning`);
    expect(w.ok()).toBeTruthy();
    const warning = await w.json();
    expect(warning.active).toBeTruthy();
    expect(warning.lead).toBe("D-1");

    const f = await request.post(`${API}/api/logirise/flow`, {
      data: { collaborative: true, record: false },
    });
    expect(f.ok()).toBeTruthy();
    const body = await f.json();
    expect(body.product.name).toBe("KnowRise");

    expect(body.steps).toHaveLength(4);
    expect(body.kpi.fracture_stop_risk).toBe(0);
  });

  test("UI: 5 cases visible, motor runs per problem, D-1 + collaborative", async ({ page }) => {
    await page.goto(WEB, { waitUntil: "domcontentloaded" });
    await expect(page.getByTestId("logirise-flow")).toBeVisible({ timeout: 25000 });
    await expect(page.locator("body")).toContainText("KnowRise");
    await expect(page.getByTestId("knowrise-pitch")).toBeVisible();
    await expect(page.getByTestId("knowrise-manifesto")).toContainText("inteligencia colectiva");
    await expect(page.getByTestId("knowrise-solves")).toContainText("Cambio de operador");
    await expect(page.getByTestId("logirise-early-warning")).toBeVisible({ timeout: 15000 });

    await expect(page.getByTestId("logirise-step-1")).toBeVisible();
    await expect(page.getByTestId("logirise-datasets")).toBeVisible();
    await expect(page.getByTestId("logirise-adjunto-iv")).toBeVisible();
    await expect(page.getByTestId("logirise-adjunto-iv")).toContainText("REAL_PUBLIC");
    await expect(page.getByTestId("logirise-adjunto-iv")).toContainText("232");
    await expect(page.getByTestId("logirise-adjunto-iv")).toContainText(/2\.?871/);



    // 5 problem buttons front and center (not buried in PLUS)
    const cases = page.getByTestId("l17-cases");
    await expect(cases).toBeVisible({ timeout: 20000 });
    await expect(page.getByTestId("l17-case-c1_pad_no_liberado")).toBeVisible();
    await expect(page.getByTestId("l17-case-c2_adelanto_12h")).toBeVisible();
    await expect(page.getByTestId("l17-case-c3_demora_ruta_18h")).toBeVisible();
    await expect(page.getByTestId("l17-case-c4_wireline_turno")).toBeVisible();
    await expect(page.getByTestId("l17-case-c5_sin_mejora")).toBeVisible();

    await expect(page.getByTestId("l17-option-a")).toBeVisible({ timeout: 60000 });
    await expect(page.getByTestId("l17-engine")).toBeVisible();
    await expect(page.getByTestId("l17-verdict")).toBeVisible();
    await expect(page.getByTestId("l17-verdict")).toContainText(/PROPONE B|ABSTENCIÓN/);

    // Switch problem → results refresh + verdict
    await page.getByTestId("l17-case-c5_sin_mejora").click();
    await expect(page.getByTestId("l17-option-a")).toBeVisible({ timeout: 90000 });
    await expect(page.getByTestId("l17-verdict")).toBeVisible();

    // Laura optional feedback
    await page.getByTestId("l17-feedback-toggle").click();
    await expect(page.getByTestId("l17-feedback")).toBeVisible();
    await page.getByTestId("l17-feedback-done").fill("Apliqué la opción recomendada en demo");
    await page.getByTestId("l17-feedback-result").fill("Set no paró; registro opcional");
    await page.getByTestId("l17-feedback-save").click();
    await expect(page.getByTestId("l17-feedback-ok")).toBeVisible({ timeout: 15000 });

    await page.getByTestId("logirise-collaborative").check();
    await expect(page.getByTestId("logirise-history-mode")).toContainText("colaborativo", { timeout: 10000 });
  });
});

