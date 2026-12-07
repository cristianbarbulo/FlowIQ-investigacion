import { test, expect } from "@playwright/test";

const WEB = process.env.PLAYWRIGHT_BASE_URL || "http://127.0.0.1:3000";

test.describe("Perfiles cambian resultados", () => {
  test("cambiar Continuidad → Costo → Conservador mueve el neto", async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto(WEB, { waitUntil: "networkidle" });
    const wb = page.getByTestId("case-workbench");
    await expect(wb).toBeVisible({ timeout: 25000 });

    await wb.getByTestId("profile-sim_continuity").check();
    await expect(wb.getByTestId("case-results")).toBeVisible({ timeout: 120000 });
    const net1 = await wb.getByTestId("result-net").innerText();
    const cost1 = await wb.getByTestId("result-cost").innerText();
    const day1 = await wb.getByTestId("case-day-h").inputValue();
    const night1 = await wb.getByTestId("case-night-h").inputValue();

    await wb.getByTestId("profile-sim_cost").check();
    await expect(wb.getByTestId("result-net")).not.toHaveText(net1, { timeout: 120000 });
    const net2 = await wb.getByTestId("result-net").innerText();
    const cost2 = await wb.getByTestId("result-cost").innerText();
    const day2 = await wb.getByTestId("case-day-h").inputValue();
    const night2 = await wb.getByTestId("case-night-h").inputValue();

    expect(net1).not.toEqual(net2);
    expect(cost1).not.toEqual(cost2);
    // parámetros del formulario también cambian
    expect(day1 !== day2 || night1 !== night2).toBeTruthy();

    await wb.getByTestId("profile-sim_conservative").check();
    await expect(wb.getByTestId("result-net")).not.toHaveText(net2, { timeout: 120000 });
    const net3 = await wb.getByTestId("result-net").innerText();
    expect(net3).not.toEqual(net1);
    expect(net3).not.toEqual(net2);
  });
});
