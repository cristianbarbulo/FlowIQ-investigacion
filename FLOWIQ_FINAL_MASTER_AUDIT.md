# FLOWIQ — FINAL MASTER AUDIT

**Proyecto:** FlowIQ — Collective Engineering Intelligence · L17  
**Rama:** `research-l17-acceptance`  
**Fecha:** 2026-12-06  
**Alcance:** cierre de integración real (no reconstrucción)

---

## 1. Resumen ejecutivo

| Dictamen | Estado |
|---|---|
| GO técnico (lab) | **GO CONDICIONAL** |
| GO demostración hackathon | **GO CONDICIONAL** |
| GO científico (superioridad económica) | **NO-GO / no afirmado** |
| GO agente LLM real investigador | **CONDICIONAL** — cableado; batería real **NOT_TESTED** (sin API key) |
| GO piloto industrial | **NO-GO** |

**Cadena verificada en esta aceptación:**  
compile → belief ampliado → déficits → **OR-Tools CP-SAT** (`policy_ortools`) → SimPy → economía → memoria SQLite/JSON → aplicabilidad.

**Qué no se afirma:** superioridad económica comercial; que el 100/100 del agente acredite el LLM; que el piloto −USD 2.000 sea un bug de desconexión del solver.

---

## 2. Los cinco problemas — estado

### Problema 1 — LLM investigador (no redactor)

| Ítem | Evidencia |
|---|---|
| Código | `flowiq_core/agent/investigator.py` — tool-calling vía `ToolGateway` |
| Orquestación | `orchestrator.py`: estrategias/diagnóstico → `investigate_with_llm` |
| Controles | allowlist + gateway + validadores + fallback determinista |
| Batería 100 | **100/100** con `prefer_llm=False` → **DETERMINISTIC**, no LLM |
| LLM real | `results/acceptance/llm_status.json` → **NOT_TESTED_NO_API_KEY** |

### Problema 2 — Motor → OR-Tools real

Evidencia embebida (`results/acceptance/optimizer_bridge_evidence.json`):

| Campo | Valor |
|---|---|
| compile_status | OK |
| capabilities | congestion_queues, crew_availability, inventory_policy |
| solver_invoked | **true** |
| deficits_changed | **true** |
| assignments_changed | **true** |
| solver_calls | 72 / 72 |
| last_solver_status | OPTIMAL |
| path | belief → synthetic_deficits(coverage_gap) → plan_depot_pad_loads (CP-SAT) |
| net_benefit prospectivo | **−2000** (implement_cost; gross_saving=0) |

Diagnóstico piloto −2000: el plan cambia (déficits/asignaciones), pero en la ventana prospectiva no hay ganancia operativa que compense el costo de implementación. **No es desconexión del solver.**

### Problema 3 — Investigación ampliada (no solo 5 semillas)

| Métrica | Valor |
|---|---|
| n_seeds | 24 |
| mecanismos | crew_change, congestion, shift_slow |
| solver_always_invoked | **true** |
| mean_delta extended vs unload_only | **0.0** |
| wins / losses / ties | 0 / 0 / 24 |
| CSV | `results/acceptance/expanded_experiment.csv` |

Conclusión: con el modelo ampliado, en este protocolo prospectivo, extended ≈ unload_only en neto (−2000). **Hipótesis de superioridad económica no confirmada.** Histórico V3 (720) se conserva aparte; no se reinterpreta +68448 retrospectivo como vigente.

### Problema 4 — Inteligencia colectiva E2E

| Usuario | Resultado |
|---|---|
| A | registra `acc_A_crew_stagger` (SQLite + JSON), approved_experimental |
| B | recupera experiencia; **applicable=true**; propone alternativa compile OK |
| C | material water → **material_incompatible** |
| persistence_ok | **true** |

Fuente: `results/acceptance/collective_intelligence.json`. Perfiles experimentales, no ingenieros de campo.

### Problema 5 — Auditoría con evidencia embebida

Esta actualización incorpora tablas y rutas a JSON/CSV de `results/acceptance/`. Evidencia adicional: `results/final_master/`, `results/conversational_agent/`, `results/regression/`.

---

## 3. Matriz de trazabilidad (resumen)

| Acción usuario | Endpoint | Solver | Estado |
|---|---|---|---|
| Pregunta factual/económica | POST /api/agent/turn | no | VERIFIED (determinista) |
| Estrategia libre | /api/agent/turn + /api/engine/* | OR-Tools | VERIFIED (compile+evaluate+bridge) |
| Confirmar propuesta | confirm_proposal | precomputado/live | CONNECTED |

Detalle: `results/acceptance/traceability_matrix.json`.

---

## 4. Seguridad smoke

| Caso | Resultado |
|---|---|
| run_shell | ACCESS_DENIED |
| execute_sql | ACCESS_DENIED |
| TrueWorld en allowlist | ausente |
| Confirmación hash inválido | no inventa 68448 |

`results/acceptance/security_smoke.json` · **No** se declara seguridad multiempresa completa.

---

## 5. Tests

| Suite | Resultado |
|---|---|
| pytest | **35 PASS** (incluye `test_optimizer_bridge`) |
| agent_benchmark prefer_llm=False | **100/100**, critical_fail=0 |
| acceptance integration | GO_CONDICIONAL_ACCEPTANCE |
| LLM real / blind 30 / comparación modelos | NOT_TESTED / NOT_RUN |

---

## 6. Arquitectura preservada

```
Datos → Agente (intent/gateway/investigator|determinista) → Engine tipado
  → OR-Tools (policy_ortools) → SimPy independiente → Economía → Memoria → Reuso
```

UI pantalla única preservada. Fallback determinista preservado. Sin LangChain / multiagente innecesario.

---

## 7. Dictamen final de aceptación

**GO CONDICIONAL** para demo de laboratorio e integración de componentes.

**NO-GO** para afirmar: (a) superioridad económica del motor ampliado, (b) validación del LLM investigador con batería real, (c) piloto industrial.

Restauración: rama `research-l17-final-engine` @ `719811d` preservada. Trabajo de aceptación en `research-l17-acceptance`.
