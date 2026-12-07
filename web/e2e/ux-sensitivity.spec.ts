import { test, expect } from "@playwright/test";

const WEB = process.env.PLAYWRIGHT_BASE_URL || "http://127.0.0.1:3000";
const API = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

test.describe("Sensibilidad datos directos", () => {
  test("API: noche 1.15 vs 4 distintos; late flat", async ({ request }) => {
    const a = await request.post(`${API}/api/evaluations`, {
      data: { scenario_id: "A_mejora", unload_h: 0.5, unload_night_h: 1.15 },
    });
    const b = await request.post(`${API}/api/evaluations`, {
      data: { scenario_id: "A_mejora", unload_h: 0.5, unload_night_h: 4.0 },
    });
    const ja = await a.json();
    const jb = await b.json();
    expect(ja.after.cost_prospective_usd).not.toEqual(jb.after.cost_prospective_usd);
    expect(ja.after.stages_done).not.toEqual(jb.after.stages_done);
    expect(ja.audit.late_prospective.identical_ops).toBeTruthy();
  });

  test("UI muestra params sin criterio libre ni chat", async ({ page }) => {
    await page.goto(WEB, { waitUntil: "networkidle" });
    const wb = page.getByTestId("case-workbench");
    await expect(wb).toBeVisible({ timeout: 25000 });
    await expect(wb.getByTestId("case-params")).toBeVisible();
    await expect(wb.getByTestId("criteria-open")).toHaveCount(0);
    await expect(wb.locator("textarea")).toHaveCount(0);
  });
});
