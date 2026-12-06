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

  test("UI pantalla: interpretar ambigüedad y aclarar", async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto(WEB, { waitUntil: "networkidle" });
    await expect(page.locator("body")).toContainText("Inteligencia colectiva", { timeout: 25000 });
    // Expandir si estuviera oculto
    const toggle = page.getByRole("button", { name: /Inteligencia colectiva|Mostrar|Ocultar/i }).first();
    if (await toggle.count()) {
      const txt = await toggle.innerText();
      if (/Mostrar/i.test(txt)) await toggle.click();
    }
    await page.getByText("Criterio humano abierto", { exact: false }).first().scrollIntoViewIfNeeded();
    const box = page.getByTestId("criteria-open");
    await expect(box).toBeVisible({ timeout: 25000 });
    await expect(box).toContainText("Engineering Engine");
    await box.getByTestId("criteria-open-input").fill("Probar descarga triple a la tarde");
    await box.getByTestId("criteria-open-interpret").click();
    await expect(box).toContainText("ambiguous", { timeout: 15000 });
    await expect(box).toContainText("Hace falta aclarar");
    await box.getByTestId("criteria-open-input").fill("Tres posiciones de descarga por la tarde");
    await box.getByTestId("criteria-open-interpret").click();
    await expect(box).toContainText("awaiting_confirmation", { timeout: 15000 });
    await box.getByTestId("criteria-open-confirm").click();
    await expect(box).toContainText("evaluated", { timeout: 60000 });
    await expect(box).toContainText("OR-Tools");
  });
});
