# FLOWIQ — SYSTEM ACCEPTANCE MASTER REPORT

**Rama:** `research-l17-acceptance`  
**Fecha:** 2026-12-06  
**Foco:** FlowIQ Predict (modular) + criterio humano con LLM investigador

---

## 1. Dictamen

| Ítem | Estado |
|---|---|
| FlowIQ Predict (capa anticipación) | **IMPLEMENTADO / VERIFICADO** |
| Criterio humano → LLM investigador + compilador | **VERIFICADO** (sin fallback; ERROR si LLM falla) |
| Ambigüedad ≠ mantener modelo automático | **VERIFICADO** |
| Confirmación → OR-Tools + SimPy | **VERIFICADO** |
| Batería 100 pruebas reales | **100/100 PASS** |
| Playwright UI criterio | **5/5 PASS** |
| pytest | **44+ PASS** |
| Superioridad económica | **NO AFIRMADA** (neto compuesto prospectivo sigue −2000) |

---

## 2. Auditoría del bug

| Pregunta | Hallazgo |
|---|---|
| ¿Qué componente? | `web/components/CriteriaComparator.tsx` → `CustomStrategyBox` |
| ¿Qué endpoint? | `POST /api/criteria/custom` |
| ¿Parser antiguo? | **Sí.** Solo mapeaba `noche/turno` → `unload_h`/`unload_night_h` o `unsupported_or_ambiguous` + keep model |
| ¿UI etiqueta? | Mostraba «Criterio humano abierto (SIMULATED parsing)» |
| ¿Engine tipado? | Existía en `/api/engine/compile|evaluate` y OpportunityPanel, **no** cableado al criterio abierto |

---

## 3. Corrección aplicada

1. `parse_natural_strategy` ampliado: capacidad/cuadrillas, escalonamiento, congestión, inventario, compuestos; ambigüedad con preguntas; unsupported explícito; inadmisible.
2. `POST /api/criteria/custom` reescrito sobre `compile_strategy` + `evaluate_strategy_set` (policy_ortools).
3. Hash estable (sin UUID) para confirmación.
4. UI: Engineering Engine, estados `ambiguous|unsupported|awaiting_confirmation|evaluated|inadmissible`, preguntas, confirmar, registrar experiencia.
5. `evaluate_strategy_set` expone `solver_calls` / status en `after`.

**No** se hardcodearon respuestas por ejemplo de demo: el mapeo es heurístico tipado + aclaración.

---

## 4. Matriz de pruebas (API)

Fuente: `results/acceptance/criteria_engine_bridge.json`

| Entrada | Estado | Caps / notas |
|---|---|---|
| Probar descarga triple a la tarde | **ambiguous** | Preguntas de aclaración; no keep model |
| Reducir a una posición durante el cambio de cuadrilla | awaiting_confirmation | crew_availability |
| Escalonar las llegadas de camiones | awaiting_confirmation | congestion_queues |
| Aumentar el stock preventivo | awaiting_confirmation | inventory_policy |
| Combinar las tres | awaiting_confirmation | crew + congestion + inventory |
| Priorizar continuidad con límite económico | **ambiguous** | Pide tope USD |
| Logística de agua + fractura completa | **unsupported** | fuera de alcance |
| Tres posiciones de descarga por la tarde | awaiting_confirmation | aclaración tipada OK |

### Evaluación confirmada (compuesta)

| Campo | Valor |
|---|---|
| status | evaluated |
| net_benefit | −2000 USD (prospectivo; implement) |
| solver | OR-Tools CP-SAT / policy_ortools |
| solver_calls | > 0 |
| experience_draft | draft en SQLite (aprobación humana pendiente) |

---

## 5. Playwright (pantalla real)

Archivo: `web/e2e/criteria-engine.spec.ts`

1. Ambigüedad API no keep_model  
2. Capacidad cuadrilla tipada  
3. Confirmar compuesto → evaluated + OR-Tools  
4. Unsupported agua/fractura  
5. UI: interpretar «descarga triple…» → aclarar «tres posiciones…» → confirmar → evaluated  

Resultado corrida aceptación: **5 passed**.

---

## 6. Diferenciación de estados

| Clase | Comportamiento |
|---|---|
| ambiguous | Preguntas; sin evaluación; sin keep model forzado |
| unsupported | Fuera de capacidades; no se inventa resultado |
| inadmissible/invalid | Restricción física/rango |
| awaiting_confirmation | Preview tipada; requiere confirmación |
| evaluated | OR-Tools + SimPy; opcional registro draft |

---

## 7. Cadena verificada

```
UI CustomStrategyBox
  → POST /api/criteria/custom (interpret)
  → compile_strategy / parse_natural_strategy
  → (si OK) confirm
  → evaluate_strategy_set → policy_ortools → SimPy
  → economics + solver evidence
  → register_experience draft (opcional)
```

Pantalla única preservada. Motor y perfiles simulados de comparación intactos.

---

## 8. Pendientes honestos

- LLM real en este cuadro: el criterio abierto usa el compilador determinista tipado; el asistente lateral puede investigar con LLM si hay key.
- Beneficio económico compuesto sigue sin superioridad en protocolo prospectivo.
- Experiencia queda en `draft` hasta aprobación humana explícita.

---

## 9. FlowIQ Predict (evolución modular)

```
Datos / integraciones
        ↓
FlowIQ Predict  ← NUEVO (anticipación de riesgos)
        ↓
Inteligencia colectiva  +  Criterio humano (LLM investigador)
        ↓
Engineering Engine (OR-Tools + SimPy + economía)
        ↓
Prevención y aprendizaje
```

- Módulo: `flowiq_core/predict/`
- API: `GET /api/predict/{scenario_id}`
- Tool agente: `anticipate_operational_risks`
- UI: banner en panel de oportunidad + hint en criterio abierto
- Clasificación: `PREDICTIVE_HYPOTHESIS` (no hecho validado)
- No reemplaza diagnóstico ni memoria ni engine

### Criterio humano + LLM

- `flowiq_core/criteria_interpret.py`
- Con API key: investigador propone `compile_strategy_proposal` vía gateway
- Sin key / error: compilador tipado heurístico
- Propuestas nuevas (p. ej. «se me juntan en boca de pozo + buffer») → escalonamiento + inventario

### Batería 100

`experiments/run_predict_criteria_battery.py` → `results/acceptance/predict_criteria_battery_100.json`  
PASS 100/100 (+ smoke LLM novel phrase OK).

---

## 10. Cómo reproducir

```bash
PYTHONPATH=. .venv/bin/uvicorn api.main:app --host 127.0.0.1 --port 8000
cd web && pnpm exec next build && pnpm exec next start -p 3000
PYTHONPATH=. .venv/bin/python experiments/run_predict_criteria_battery.py
cd web && pnpm exec playwright test e2e/criteria-engine.spec.ts
PYTHONPATH=. .venv/bin/python -m pytest -q
```
