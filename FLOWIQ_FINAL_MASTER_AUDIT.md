# FLOWIQ — FINAL MASTER AUDIT

**Proyecto:** FlowIQ — Collective Engineering Intelligence · L17  
**Rama:** `research-l17-final-engine`  
**Fecha:** 2026-12-06  
**Commit base agente:** `c389a93` · extensión engine sobre ese trabajo

---

## 1. Resumen ejecutivo

Se cerró el ciclo de producto **sin reconstruir** el agente conversacional ni la pantalla única: se añadió el **Engineering Engine** tipado (capacidades, estrategias, compilación, evaluación SimPy) y se extendió el modelo operativo para congestión/colas, capacidad de cuadrillas de recepción e inventario preventivo.

| Dictamen | Estado |
|---|---|
| GO técnico (lab) | **GO CONDICIONAL** |
| GO demostración hackathon | **GO CONDICIONAL** |
| GO científico (superioridad económica vs convencional) | **NO-GO / no afirmado** |
| GO piloto industrial | **NO-GO** (falta datos/campo) |

**Qué se consiguió:** motor extensible evaluable; agente integrado; UI 01/02/03; ablación de filtro aislada; regresión agente 100/100; pytest 33 PASS.

**Qué falta:** experimento a escala V3 con modelo ampliado; prueba humana; superioridad económica demostrada; logística agua/fractura completa.

---

## 2. Arquitectura definitiva

```
UI pantalla única
  ├ Fuentes / KPI / 01 Problema / 02 Criterio tipado / 03 Comparación
  ├ Agente /api/agent/turn (preservado)
  └ Engine /api/engine/{capabilities,compile,evaluate}

flowiq_core/engine/
  registry · strategy · compiler · evaluate

simulation/
  OperationalBelief extendido + SimPy (slots, stagger, crew windows)
```

Seguridad: allowlist de tools; sin código arbitrario; TrueWorld solo en evaluador.

---

## 3. Cambios vs versión anterior

| Preservado | Ampliado | Descartado |
|---|---|---|
| Agente controlado + validadores | Capacidades congestion/crew/inventory | LangChain / frameworks extra |
| OR-Tools + demo bundle | Estrategias tipadas + composición | Reescribir TMS/ERP |
| Resultados V3 históricos | Ablación filtro aislada (piloto) | Reinterpretar +68448 como vigente |
| Identidad visual petrol | Secciones 01–03 en panel central | Dark theme del mock como rediseño total |

---

## 4. Datos

Sin cambio de clasificación: Adjunto IV REAL_PUBLIC; logística SIMULATED; costos ASSUMPTION. Engine no inventa fuentes.

---

## 5–7. Modelo, capacidades, estrategias

Ver `results/final_master/capability_registry.json` y `flowiq_core/engine/`.

Ops: `SET_PARAMETER`, `SET_CONDITIONAL_PARAMETER`, `SET_AVAILABILITY_WINDOW`, `SET_DISPATCH_POLICY`, `SET_INVENTORY_POLICY`, `KEEP_CURRENT_MODEL`.

UNSUPPORTED explícito: logística integral agua + cuadrillas de fractura.

---

## 8–9. Simulación / economía

SimPy: posiciones efectivas, stagger de despacho, ventanas de cuadrilla de recepción, buffer de inventario.  
Economía: `opportunity_net_benefit` prospectivo; implement cost; no doble conteo deliberado documentado en evaluate.

Piloto (5 semillas): ver `ablation_results.csv`. Composición A/B/A+B no suma beneficios (`combined` evaluado como unidad). En el piloto, nets ≈ −2000 (implement) → **no hay mejora económica fabricada**.

---

## 10. Inteligencia conversacional

Auditoría previa: `FLOWIQ_CONVERSATIONAL_AGENT_MASTER_AUDIT.md` · dictamen GO CONDICIONAL.

Regresión post-engine: `results/regression/post_engine_agent.json` → **100/100**, critical_fail=0.

Tools nuevas cableadas al registry/gateway sin romper contratos previos.

---

## 11–12. Criterio humano / memoria

Perfiles simulados + comparador conservados. Filtro de aplicabilidad: ablación on/off con mismo corpus (`filter_ablation` en manifest). Water rechazado solo con filtro.

---

## 13–16. Protocolo y resultados

Protocolo piloto congelado en `experiment_protocol.json`.  
No se reabrió el lab 720 para “forzar” un +5%. Resultados V3 históricos intactos: FlowIQ no superó de forma concluyente al convencional; el engine amplía representabilidad, no garantiza rentabilidad.

---

## 17. Prueba humana

**NOT TESTED**

---

## 18. Seguridad

Sin SQL/shell/TrueWorld al agente. Hard constraints no modificables por conversación. Tests engine + regresión agente.

---

## 19–20. Pantalla / E2E

Misma ruta. Centro: 01 problema · 02 criterio tipado (compilador) · 03 comparación. Agente a la derecha. API engine verificada en vivo.

---

## 21. Rendimiento

Evaluación engine piloto: segundos por seed en local. Agente determinista sub-segundo.

---

## 22. Limitaciones industriales

Sin OT, sin Avancargo/SAP real, sin certificación de campo, sin superioridad económica demostrada a escala.

---

## 23. Matriz de aceptación

Ver `results/final_master/acceptance_matrix.json`.

---

## 24. Reproducibilidad

```bash
git checkout research-l17-final-engine
PYTHONPATH=. .venv/bin/python -m pytest -q
PYTHONPATH=. .venv/bin/python experiments/agent_benchmark/run_agent_benchmark.py
PYTHONPATH=. .venv/bin/python experiments/run_engine_ablation_pilot.py
PYTHONPATH=. .venv/bin/uvicorn api.main:app --host 127.0.0.1 --port 8000
cd web && pnpm dev
```

Keys opcionales: `OPENAI_API_KEY` / `ANTHROPIC_API_KEY`. Sin cloud DB.

---

## 25. Dictamen final

- **Técnico / demo:** GO CONDICIONAL — sistema usable de punta a punta en lab.  
- **Científico comercial:** no afirmar mejora económica acumulativa.  
- **Industrial:** NO-GO hasta validación con datos reales.

**El software calcula. El ingeniero valida. La organización aprende.**
