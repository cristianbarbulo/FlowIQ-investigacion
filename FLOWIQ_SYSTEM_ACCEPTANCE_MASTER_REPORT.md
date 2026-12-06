# FLOWIQ — SYSTEM ACCEPTANCE MASTER REPORT

**Rama:** `research-l17-acceptance`  
**Fecha:** 2026-12-06  
**Foco de esta actualización:** BUG CRÍTICO — criterio humano abierto desconectado del Engineering Engine

---

## 1. Dictamen

| Ítem | Estado |
|---|---|
| Criterio humano abierto → Engine tipado | **CORREGIDO / VERIFICADO** |
| Ambigüedad ≠ mantener modelo automático | **VERIFICADO** |
| Confirmación → OR-Tools + SimPy | **VERIFICADO** |
| Playwright UI real | **5/5 PASS** (`web/e2e/criteria-engine.spec.ts`) |
| pytest | **42 PASS** |
| Superioridad económica | **NO AFIRMADA** (neto compuesto −2000 prospectivo) |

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

## 9. Cómo reproducir

```bash
PYTHONPATH=. .venv/bin/uvicorn api.main:app --host 127.0.0.1 --port 8000
cd web && pnpm exec next build && pnpm exec next start -p 3000
cd web && pnpm exec playwright test e2e/criteria-engine.spec.ts
PYTHONPATH=. .venv/bin/python -m pytest -q
```
