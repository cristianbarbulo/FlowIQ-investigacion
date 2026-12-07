import { test, expect } from "@playwright/test";

const API = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
const WEB = process.env.PLAYWRIGHT_BASE_URL || "http://127.0.0.1:3000";

async function interpret(request: import("@playwright/test").APIRequestContext, text: string) {
  const r = await request.post(`${API}/api/criteria/custom`, {
    data: {
      scenario_id: "A_mejora",
      label: "Criterio humano abierto",
      hypothesis_text: text,
      confirm: false,
    },
  });
  expect(r.ok()).toBeTruthy();
  return r.json();
}

test.describe("Criterio humano ↔ Engineering Engine", () => {
  test("ambigüedad no fuerza keep_model", async ({ request }) => {
    const d = await interpret(request, "Probar descarga triple a la tarde");
    expect(d.status).toBe("ambiguous");
    expect((d.clarifying_questions || []).length).toBeGreaterThan(0);
    expect(d.engine).toBe("engineering_engine_v1");
  });

  test("capacidad cuadrilla tipada", async ({ request }) => {
    const d = await interpret(request, "Reducir a una posición durante el cambio de cuadrilla");
    expect(d.status).toBe("awaiting_confirmation");
    expect(d.capabilities_used || []).toEqual(expect.arrayContaining(["crew_availability"]));
  });

  test("escalonar + inventario + confirmar evalúa OR-Tools", async ({ request }) => {
    const text =
      "Reducir a una posición en cambio de cuadrilla, escalonar llegadas y aumentar el stock preventivo";
    const draft = await interpret(request, text);
    expect(draft.status).toBe("awaiting_confirmation");
    const ev = await request.post(`${API}/api/criteria/custom`, {
      data: {
        scenario_id: "A_mejora",
        hypothesis_text: text,
        confirm: true,
        proposal_hash: draft.hash,
        register_experience: false,
      },
    });
    expect(ev.ok()).toBeTruthy();
    const body = await ev.json();
    expect(body.status).toBe("evaluated");
    expect(body.economics).toBeTruthy();
    expect(body.solver?.name).toMatch(/OR-Tools/);
    expect(Number(body.solver?.calls || 0)).toBeGreaterThan(0);
  });

  test("no soportado agua/fractura", async ({ request }) => {
    const d = await interpret(
      request,
      "Simular logística de agua completa y cuadrillas de fractura completa",
    );
    expect(d.status).toBe("unsupported");
  });

  test("UI pantalla: caso único evalúa con OR-Tools", async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto(WEB, { waitUntil: "networkidle" });
    await expect(page.locator("body")).toContainText("Inteligencia colectiva", { timeout: 25000 });
    const wb = page.getByTestId("case-workbench");
    await expect(wb).toBeVisible({ timeout: 25000 });
    await wb.getByTestId("case-evaluate").click();
    await expect(wb.getByTestId("case-results")).toBeVisible({ timeout: 90000 });
    await expect(wb.getByTestId("case-results")).toContainText("OR-Tools");
    await expect(wb.getByTestId("case-results")).toContainText("Beneficio neto");
  });
});

