# Informe de aceptación — FlowIQ (perfeccionamiento hackathon)

Fecha: 2026-12-06. Rama: `research-l17-v3`.

## Resumen ejecutivo

| Prioridad | Resultado |
|---|---|
| P0 Contradicciones visuales / 68 448 | **PASS** — UI/API claim = prospectivo (−2000). Retrospectivo solo bajo endpoint histórico. |
| P1 Aprendizaje entre campañas | **PASS (ciencia)** — experimento corrido; **E no supera a C** de forma demostrable. |
| P2 LLM real + tools | **BLOCKED** sin API key; código cableado; fallback **PASS**. |
| P3 Rediseño UI | **PASS** (build + capturas; Playwright actualizado). |
| P4 Prueba de producto | **PASS** parcial (ingest→detect→eval→memory→learning API); LLM real no ejecutado. |

Dictamen: **GO CONDICIONAL** (sin superioridad económica afirmada).

---

## Detalle

### P0 — Horizontes

| Check | Resultado |
|---|---|
| `GET /api/scenarios/A_mejora` net | −2000 |
| Sin `economics_retrospective_historical` en payload UI | PASS |
| Comparador `potential_improvement_usd` | −2000 |
| Chat refs `net_benefit_prospective` | −2000 |
| Histórico bajo `/historical-retrospective` | Disponible a pedido |

### P1 — Aprendizaje entre campañas

Entregables: `LEARNING_ACROSS_CAMPAIGNS_PROTOCOL.md`, `LEARNING_ACROSS_CAMPAIGNS_RESULTS.md`, CSV, summary JSON, gráfico.

Hallazgo: E mejora vs A en media débil; **no supera a C** con IC que incluye 0. Filtro de aplicabilidad sí ayuda vs D. Negativos preservados.

### P2 — LLM

| Check | Resultado |
|---|---|
| Orquestador OpenAI/Anthropic + tools | Implementado |
| `/api/chat/llm` sin key | **BLOCKED** + instrucciones |
| Fallback determinista | PASS |
| Ejecución real con provider | **NOT TESTED** |

Ver `LLM_INTEGRATION_TESTS.md`.

### P3 — UI

Ver `UI_ACCEPTANCE.md`. Capturas: `demo/screenshots/flowiq_1440x900.png`, `flowiq_1280x800.png`.

### P4 — Recorrido

1. Ingesta TMS — PASS  
2. Desviación en escenario A — PASS  
3. Experiencias / aplicabilidad — PASS  
4. Propuesta humana (custom / chat) — PASS (fallback); LLM BLOCKED  
5. Confirmación — PASS (UI)  
6. Evaluación matemática prospectiva — PASS (−2000)  
7. Memoria SQLite — PASS (previo)  
8–10. Campañas independientes — PASS vía experimento P1 (no confundir recuperación con valor demostrado)

---

## Negativos (no ocultar)

1. −5% económico V3: no cumplido.  
2. 68 448 retrospectivo: no es claim de demo.  
3. Prospectivo A: neto −2000.  
4. Aprendizaje entre campañas: E ≉ mejor que C.  
5. LLM real: BLOCKED sin credenciales.  
6. Sin H8 humano / sin Avancargo comercial.

## Artefactos

- `ACCEPTANCE_REPORT.md` (este)
- `GO_NO_GO_FINAL.md`
- `LEARNING_ACROSS_CAMPAIGNS_*`
- `LLM_INTEGRATION_TESTS.md`
- `UI_ACCEPTANCE.md`
- `results/final/learning_across_campaigns.csv`
- `charts/v3/learning_across_campaigns.png`
