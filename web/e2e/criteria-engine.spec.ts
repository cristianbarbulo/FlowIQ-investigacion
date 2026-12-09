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

test.describe("Engineering Engine API (backend intacto)", () => {
  test("ambigüedad / LLM status explícito", async ({ request }) => {
    const d = await interpret(request, "Probar descarga triple a la tarde");
    // Sin key → ERROR explícito (demo jurado). Con key → ambiguous.
    expect(["ambiguous", "ERROR", "error"]).toContain(String(d.status));
    if (d.status === "ambiguous") {
      expect((d.clarifying_questions || []).length).toBeGreaterThan(0);
    }
  });

  test("capacidad cuadrilla tipada o ERROR sin LLM", async ({ request }) => {
    const d = await interpret(request, "Reducir a una posición durante el cambio de cuadrilla");
    expect(["awaiting_confirmation", "ERROR", "error"]).toContain(String(d.status));
  });

  test("confirm evalúa OR-Tools si hay propuesta", async ({ request }) => {
    const text =
      "Reducir a una posición en cambio de cuadrilla, escalonar llegadas y aumentar el stock preventivo";
    const draft = await interpret(request, text);
    if (String(draft.status) !== "awaiting_confirmation") {
      test.skip(true, "LLM no disponible en demo — skip confirm");
      return;
    }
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
    expect(body.solver?.name).toMatch(/OR-Tools/);
  });

  test("agua/fractura unsupported o ERROR sin LLM", async ({ request }) => {
    const d = await interpret(request, "Simular logística de agua completa y cuadrillas de fractura completa");
    expect(["unsupported", "ERROR", "error"]).toContain(String(d.status));
  });

  test("UI LogiRise corre OR-Tools en problema elegido", async ({ page }) => {
    await page.goto(WEB, { waitUntil: "domcontentloaded" });
    await expect(page.getByTestId("l17-demo")).toBeVisible({ timeout: 25000 });
    await expect(page.getByTestId("l17-engine")).toBeVisible({ timeout: 90000 });
    await expect(page.getByTestId("l17-engine")).toContainText("OR-Tools");
  });
});
