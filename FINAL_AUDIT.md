# FINAL_AUDIT — matriz de componentes

Fecha: 2026-12-06. Rama: `research-l17-v3`.

| Componente | Estado | Evidencia | Problema | Impacto | Corrección | Prioridad | Validación |
|---|---|---|---|---|---|---|---|
| Adjunto IV | Validado | SHA256 + calibración v3 | — | — | — | — | Reproducido 5064 / p50 232.286 |
| Protocolo costo V2 doc | Incorrecto (doc) | fórmula con toneladas | Unidades | Confusión | ECONOMIC_UNIT_VALIDATION | P0 | Doc + código alineados |
| Costo pending impl | Validado | Costs.pending_stage_usd=24k | — | — | Comentario unidades | P0 | test_temporal |
| Replay desde t=0 | Incorrecto (método) | run_lab_v3 histórico | Ahorro retrospectivo | Sesgo | belief_change_at | P0 | test + heldout |
| OR-Tools en loop | Validado | 9857 calls V3 | — | — | — | — | test_optimizer_v3 |
| Fuga temporal | Validado | as_of + tests | — | — | V2 | — | test_audit_fixes |
| E vs C detect | Parcial→corregido | FP E=0; detect 0.75 | Umbral media | Peor recall | híbrido + heldout | P1 | heldout 1.0/1.0 |
| Memoria filtro | Validado | FP D 0.33 vs E 0 | — | — | — | — | V3 eval |
| Colaboración externa | Funcional insuficiente | gateway | Sin beneficio medido | Bajo | Conservar límites | P2 | audit seguridad |
| Adaptadores UI | Parcial | badges | Solo etiqueta | Medio | TMS mock eventos | P5 | test_tms |
| Chat LLM | No cableado | determinista | Sin endpoint LLM | Medio | documentar FAIL | P2 | ACCEPTANCE_REPORT #2 |
| Comparador criterios | Validado | UI+lab | Perfiles sim | — | custom API | P3 | criteria tests |
| Memoria persistente | Validado | SQLite | — | — | memory_store | P4 | test_memory_persist |
| UI pantalla única | Validado | web build | — | — | conservada | P6 | playwright |
| Playwright | Funcional | e2e/ | Requiere servers | — | jury-flow.spec | P7 | correr local |
| −5% económico | Ausente | verdict_v3 | No alcanzado | Alto científico | No forzar | — | RESULTS_FINAL |
| H8 humano | Ausente | — | Sin sujetos | Alto | Pendiente | — | N/A |
| Conexión Avancargo real | Ausente | — | Sin credenciales | — | Fuera de alcance | — | etiquetado |

## Clasificación global

**GO CONDICIONAL** — ver `GO_NO_GO_FINAL.md`.
