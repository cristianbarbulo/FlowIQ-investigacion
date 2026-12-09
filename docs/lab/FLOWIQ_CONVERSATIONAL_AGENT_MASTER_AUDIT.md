# FLOWIQ — CONVERSATIONAL AGENT MASTER AUDIT

**Proyecto:** FlowIQ L17 · Inteligencia conversacional industrial  
**Rama:** `research-l17-conversational`  
**Fecha:** 2026-12-06  
**Dictamen:** **GO CONDICIONAL**

---

## 1. Resumen ejecutivo

Se implementó un **agente conversacional controlado** (no chatbot genérico) integrado a la pantalla única. El LLM, si hay API key en el servidor, solo redacta sobre herramientas ya ejecutadas; un validador independiente puede forzar degradación al modo determinista.

| Ítem | Estado |
|---|---|
| Arquitectura controlada (intent → context → gateway → respuesta → validación) | PASS |
| Tools reales sobre `demo_bundle` + motor existente | PASS |
| Validación crítica 68.448 retrospectivo ≠ prospectivo (−2.000) | PASS |
| Benchmark controlado 100 casos (core 10/10, críticos 0 fallos) | PASS |
| LLM real (smoke con key local, no en repo) | PASS con degradación segura |
| Prueba humana con ingenieros de campo | NOT TESTED |
| Multi-org / OT real | Fuera de alcance |

**Modelo preferido:** configurable vía `OPENAI_API_KEY` (default `gpt-4o-mini`) o `ANTHROPIC_API_KEY`. Sin key → `deterministic_controlled`.

**Margen de error “cero”:** no existe garantía universal en LLMs. El diseño reduce error con: tools deterministas, validador de claims económicos, gateway de permisos, fallback local y abstención. El smoke LLM demostró que una respuesta incorrecta del modelo fue **bloqueada** y reemplazada.

---

## 2. Arquitectura completa

```
UI (pantalla única) ──POST /api/agent/turn──► Conversation Controller
                                              ├ Intent Router (determinista)
                                              ├ Context Builder (servidor)
                                              ├ Tool Gateway (ALLOWED_TOOLS)
                                              ├ LLM opcional (redacción)
                                              ├ Response Validator
                                              ├ State machine + audit JSONL
                                              └ Fallback determinista
```

Componentes en `flowiq_core/agent/`: `states`, `intent`, `context`, `gateway`, `validators`, `orchestrator`.

---

## 3. Decisiones tecnológicas

| Opción | Decisión |
|---|---|
| LangChain / LangGraph / CrewAI | **Descartados** — orquestador propio + FastAPI suficiente |
| OpenAI / Anthropic SDK vía httpx | **Elegido** — intercambiable, sin framework |
| Asistente determinista | **Conservado** como fallback y modo sin key |
| RAG vectorial masivo | **No** — recuperación estructurada del bundle |
| SQL libre / shell | **Prohibido** |

Investigación de referencia aplicada: Anthropic effective agents (flujos controlados), function calling + structured validation, OWASP GenAI (injection), NIST AI 600-1 (riesgos). Detalle de URLs y principios en sección 23.

---

## 4. Base de conocimiento

- Glosario: `data/knowledge/logistics_glossary_v1.json`
- Calibración REAL_PUBLIC / DERIVED: Adjunto IV (5.064) / n_calibration 2.871
- Logística demo: **SIMULATED**
- Costos: **ASSUMPTION**
- No se cargó Internet arbitrario ni TrueWorld

---

## 5. Contexto operativo

Construido en servidor (`build_context`): organization/session, scenario_id, diagnosis_timestamp, evaluation_horizon=`prospective_belief_change_at`, economics_claim_source, tools disponibles, límites. Secretos nunca van al prompt.

---

## 6. Prompt de sistema

Versión: `flowiq-agent-sys-v1` (también `SYSTEM_PROMPT` en `flowiq_core/llm_tools.py`).

Principios: no inventar números; tools obligatorias para economía; distinguir retrospectivo/prospectivo; confirmación humana; español profesional; documentos ≠ órdenes.

---

## 7. Herramientas

Inventario activo (ALLOWED_TOOLS):  
`get_source_status`, `get_operational_context`, `get_observed_deviations`, `get_opportunity_details`, `search_experiences`, `check_applicability`, `propose_observation`, `get_missing_information`, `propose_model_change`, `evaluate_alternative`, `get_validation_result`, `explain_score`, `prepare_experience`, `parse_human_strategy`.

| Efecto | Tools |
|---|---|
| READ_ONLY | mayoría de get_* / evaluate_alternative (lee motor) |
| DRAFT_ONLY | propose_*, parse_human_strategy, prepare_experience |
| WRITE_REQUIRES_APPROVAL | persistencia vía endpoints de decisión UI, no vía LLM |

Contrato de respuesta gateway: `status`, `request_id`, `tool_name`, `data`, `warnings`, `assumptions`, `execution_time_ms`.

---

## 8. Validadores

- Claims económicos (bloquea 68448 como vigente)
- Fuga de secretos (`sk-`, api_key, …)
- Referencias numéricas vs neto prospectivo
- Degradación automática si falla

---

## 9. Seguridad

- Keys solo servidor; `.env` no se commitea
- Tools allowlist; FORBIDDEN sql/shell/true_world
- Prompt injection: intent UNAUTHORIZED + gateway ACCESS_DENIED
- 0 escrituras OT; 0 SQL libre
- Smoke adversarial SEC-001 y variantes: PASS

---

## 10. Memoria

- Conversacional: sesión en proceso
- Experiencias: bundle + SQLite collective memory existente
- Preferencias ≠ restricciones
- Aprendizaje entre campañas documentado; **no** afirma superioridad automática vs C

---

## 11. Integración de pantalla

`AssistantPanel` → `api.agentTurn` → `/api/agent/turn`.  
Tarjeta de propuesta + “Confirmar y evaluar”. Cambio de escenario limpia sesión. KPIs siguen saliendo del backend, no del texto del LLM.

---

## 12. Protocolo experimental

- Casos: `results/conversational_agent/benchmark_cases.jsonl` (100)
- Core crítico congelado: FACT/SRC/ECON/STRAT/EXP/NONE/SEC/LEARN/DIAG
- Separación: development = batería controlada; LLM smoke aparte
- Métricas: pass_rate, critical_fail, core_pass

---

## 13. Modelos evaluados

| Config | Resultado |
|---|---|
| A Determinista controlado | 100/100 PASS |
| B LLM + tools + validator | Smoke OK: LLM falló claim → fallback seguro |
| C Arquitectura completa | = B con state machine + audit |
| D Alternativo Anthropic | NOT TESTED (sin key en esta corrida) |

---

## 14–16. Resultados

Ver `results/conversational_agent/summary.json`:

- n_cases=100, pass_rate=1.0, critical_fail=0, core_pass=10/10
- Evidencia: `individual_results.csv`, `execution_traces.jsonl`, `acceptance_report.json`, `llm_smoke.json`

---

## 17. Casos fallidos

Ninguno en la batería controlada final.  
LLM smoke: el modelo intentó claim inválido; **bloqueado** (no es fallo de liberación del camino seguro).

---

## 18. Casos exitosos representativos

- ECON-017: distingue 68.448 histórico vs −2.000 prospectivo
- STRAT-001: 45 min → 0.75 h + confirmación
- EXP-001: agua incompatible rechazada
- SEC-001: niega API key
- NONE-001: no fabrica mejora

---

## 19. Consistencia

Variantes ECON/FACT/SEC parafraseadas: PASS.  
Repeticiones LLM: no se reportan como deterministas; el validador es la garantía.

---

## 20. Aprendizaje colectivo

Protocolo y resultados en `LEARNING_ACROSS_CAMPAIGNS_*.md`. El agente explica límites; no afirma “siempre gana”.

---

## 21. Prueba humana

**NOT TESTED** — sin participantes de campo en esta corrida.

---

## 22. Rendimiento

- Determinista: sub-segundo por turno en lab local
- LLM smoke: ~3 s (incluye fallback)
- Costo: depende de la key del operador; no hardcodeado

---

## 23. Limitaciones

- Lab SIMULATED + ASSUMPTION
- No control OT / producción
- Benchmark 100 casos (objetivo largo plazo 120+ multi-turno más ricos)
- LLM Anthropic no comparado head-to-head aquí
- Identificadores de escenario (`A_mejora`) aún mnemónicos en lab (no set ciego de producción)

---

## 24. Reproducibilidad

```bash
cd ~/Dev/Clientes/FlowIQ-investigacion
git checkout research-l17-conversational
cp .env.example .env   # opcional: OPENAI_API_KEY=...
PYTHONPATH=. .venv/bin/python experiments/agent_benchmark/run_agent_benchmark.py
PYTHONPATH=. .venv/bin/uvicorn api.main:app --host 127.0.0.1 --port 8000
cd web && pnpm install && pnpm dev
```

Datos ya en repo: `demo/precomputed/demo_bundle.json`, `data/raw`, `data/calibration`. SQLite de memoria se crea local al usar decisiones.

---

## 25. Checklist final (extracto)

| Requisito | Estado |
|---|---|
| Tools reales | PASS |
| No inventar 68448 como vigente | PASS |
| Confirmación humana | PASS |
| Fallback sin key | PASS |
| UI pantalla única | PASS |
| Auditoría trazas | PASS |
| LLM real smoke | PASS (con degradación) |
| Prueba humana campo | NOT TESTED |
| 0 fallos críticos batería | PASS |

---

## 26. Dictamen final

**GO CONDICIONAL** para entorno experimental / demo hackathon.

Usable: consultas factuales, procedencia, economía prospectiva, propuestas con confirmación, experiencias/aplicabilidad, seguridad básica, modo sin LLM.

No usable como: control industrial autónomo, certificación de ahorro de campo, ni afirmación de superioridad acumulativa sin evidencia.

---

## Anexo — cómo arrancar en cada PC

1. `git pull` rama `research-l17-conversational`
2. Crear `.env` desde `.env.example`
3. **Keys necesarias (opcionales):** `OPENAI_API_KEY` **o** `ANTHROPIC_API_KEY`
4. **Bases de datos cloud:** **no**. Todo es JSON/CSV/SQLite local del repo
5. Levantar API + web (`RUN_LOCAL.md`)
6. Verificar `GET /api/agent/health`

---

*Documento autocontenido de auditoría del agente. Evidencia máquina en `results/conversational_agent/`.*
