# ESTADO COMPLETO FLOWIQ — Punta a punta

**Fecha:** 2026-12-06  
**Rama activa:** `research-l17-v3`  
**Dictamen científico vigente:** **GO CONDICIONAL** (`GO_NO_GO_V3.md`)  
**Competición:** Vaca Muerta Build 2026 · L17 · idioma español · mercado energético AR  

Este documento inventaría **todo lo que existe, cómo funciona, cómo se ve, qué carga cada pieza, qué resultados tenemos y qué falta** respecto del Master Spec V3 + el requisito de inteligencia colectiva / variabilidad de criterio.

---

## 1. Qué es FlowIQ (definición operativa)

FlowIQ **no** es otro TMS ni otro optimizador de camiones.

Es una capa que reconstruye:

**Contexto → Problema → Decisión → Ejecución → Resultado → Evidencia → Oportunidad → Validación → Aprendizaje**

sobre sistemas existentes, con el ingeniero como responsable, y con evaluación objetiva (mismo simulador + mismo optimizador) antes de incorporar conocimiento.

Hipótesis de producto reforzada:

> La diversidad de criterios humanos genera alternativas. La tecnología las evalúa. La evidencia permite aprender. La organización evoluciona.

---

## 2. Mapa de ramas y conservación

| Rama | Commit / estado | Contenido |
|---|---|---|
| `research-l17` | `66564c9` | Etapa 1 — laboratorio de **selección de políticas** (archivado) |
| `research-l17-etapa2` | `c0ffbd7` | Etapa 2 — **mejora de supuestos** + fixes de auditoría |
| `research-l17-v3` | working tree (cambios sin commit) | Spec V3: OR-Tools real, API, UI, comparador de criterios |

Árbol vigente: solo `results/v3/` + `results/final/`. Etapas 1–2 archivadas en ramas git (`research-l17`, `research-l17-etapa2`), no en el working tree.

---

## 3. Arranque local (lo que funciona hoy)

```bash
cd ~/Dev/Clientes/FlowIQ-investigacion
make setup          # deps Python + pnpm web
make test           # pytest
make demo-api       # http://127.0.0.1:8000
make demo-web       # http://127.0.0.1:3000
```

| Servicio | URL | Estado |
|---|---|---|
| API FastAPI | `/api/health` | Operativa (modo determinista, sin LLM obligatorio) |
| UI Next.js | `/` pantalla única | Build OK; demo contra API |
| Laboratorio V3 | `experiments/run_lab_v3.py` | Ejecutado; artefactos en `results/v3/` |
| Comparador criterios | `experiments/run_criteria_compare.py` | Ejecutado; `results/v3/criteria_compare/` |

---

## 4. Datos: qué carga cada fuente

### 4.1 Adjunto IV (REAL_PUBLIC)

| Campo | Valor |
|---|---|
| Archivo | `data/raw/adjunto_iv.csv` |
| SHA-256 | `89667938ced0fe4fb7d80809f2985b17822348f045c15ace214b0c80ba91ef40` |
| Filas | 5 064 |
| Uso | Calibración de arena/etapa — **no** logística de camiones |

### 4.2 Calibración Vaca Muerta (DERIVED)

| Campo | Valor |
|---|---|
| Archivo | `data/calibration/vm_distributions_v3.json` |
| n calibración | 2 871 |
| Mediana arena/etapa | **232.286 t** (calculada, no hardcodeada en producto) |
| Manifiesto | `data/manifests/DATA_PROVENANCE_MANIFEST.json` |

### 4.3 Lo que el Adjunto IV NO tiene (explícito en UI)

Tiempos de descarga, GPS, pedidos, costos contractuales, decisiones de ingenieros, agendas futuras.

### 4.4 Laboratorio logístico (SIMULATED)

Pads, sets, depósitos, camiones, pedidos, descargas, interrupciones — generados por SimPy (`simulation/model_v2.py`).

### 4.5 Costos (ASSUMPTION)

USD/h de idle de set, espera de camión, km, etapa pendiente, implementación — `flowiq_core/economics.py` / `Costs` en el simulador. **Nunca** inventados por LLM.

### 4.6 Clasificación obligatoria visible

`REAL_PUBLIC` · `DERIVED` · `SIMULATED` · `ASSUMPTION` · `VALIDATED_EXPERIMENTAL`  
(UI: badges en fuentes / KPIs).

---

## 5. Arquitectura científica (mundos separados)

```
TrueWorld (evaluador)  ──inaccesible──►  ObservationLog.as_of(t)
OperationalBelief      ──► policy_ortools (CP-SAT)
Diagnóstico (A–E / perfiles) ──► proposed_change ──► apply_opportunity
Replay MISMO policy_ortools + belief nuevo ──► Metrics + economía
```

| Pieza | Archivo | Rol |
|---|---|---|
| Creencia operativa | `simulation/world.py` | `unload_h`, `unload_night_h`, capacidad, etc. |
| Mundo verdadero | `TrueWorld` | Mecanismos: shift, congestion, crew, noise, alt_cause… |
| Observaciones | `ObservationLog.as_of` | Sin futuro |
| Simulador | `simulation/model_v2.py` | Masa, tránsito, ciclos camión, pendiente |
| Planner | `optimization/cpsat_planner.py` | OR-Tools CP-SAT |
| Política | `policy_ortools` | Invoca solver cada hora de sim |
| Diagnóstico | `flowiq_core/improvement.py` | B/C/D/E/F |
| Memoria | `flowiq_core/experience.py` | CBR + `applicability()` |
| Criterios | `flowiq_core/criteria.py` | Perfiles SIMULADOS + comparación |
| Seguridad org | `flowiq_core/security.py` | Gateway de campos |

**Test de aislamiento:** `tests/test_optimizer_v3.py` verifica que el blob de observaciones no expone atributos de `TrueWorld`.

---

## 6. Optimizador — evidencia de ejecución real

| Métrica | Valor |
|---|---|
| Tecnología | OR-Tools CP-SAT |
| Integración | `policy_ortools` en **todos** los métodos A–F |
| Llamadas totales piloto V3 | **9 857** |
| Media por replay | ~68 |
| Estados | OPTIMAL / FEASIBLE / INFEASIBLE / UNKNOWN / TIME_LIMIT |
| Principio | Mismo optimizador antes y después del cambio de belief |

Corrección auditoría **§7.1**: el solver ya no es decorativo.

---

## 7. Laboratorio V3 — diseño y resultados

### 7.1 Diseño congelado (`EXPERIMENT_PROTOCOL_V3.md`)

- 24 escenarios (8 wrong_assumption / 8 alt_cause / 8 adequate)
- Split pares=dev, impares=eval
- `t_diag=36 h`, horizonte 72 h, semilla `20261206`
- Umbral económico: −5 % vs mejor de B/C en desarrollo
- Humano −30 %: **N/A sin sujetos**

### 7.2 Comparadores

| Código | Método |
|---|---|
| A | Modelo original |
| B | Recalibración estadística |
| C | Diagnóstico por eventos |
| D | Memoria **sin** filtro duro |
| E | FlowIQ (filtro + abstención) |
| F | Oracle (techo; no competidor) |

### 7.3 Resultados evaluación (n=12, ref=C_events)

| Método | Costo mediano | Δ% vs ref | FP | detect_ok | solver/media |
|---|---:|---:|---:|---:|---:|
| A | 1 467 232 | 0.0 | 0.00 | 0.67 | 68.1 |
| B | 1 467 232 | 0.0 | 0.00 | 0.75 | 68.1 |
| C | 1 469 230 | 0.0 | 0.00 | **1.00** | 68.1 |
| D | 1 461 436 | −0.27 | **0.33** | 0.33 | 68.1 |
| E | 1 467 232 | 0.0 | **0.00** | 0.75 | 68.1 |
| F | 1 466 112 | 0.0 | 0.00 | 1.00 | 68.1 |

Fuente: `results/v3/summary_eval.csv`, `verdict_v3.json`.

### 7.4 Lectura científica

| Hipótesis | Estado |
|---|---|
| H1 Detección | Parcial (E 75 %, C 100 %) |
| H4 Mismo optimizador + cambio de modelo | **Mecanismo sí**; ventaja económica ≥5 % **no** |
| H6 Abstención | **Sí** (FP E=0 vs D=0.33) |
| H5 Memoria | Valor en control de FP; no superioridad económica clara |
| H8 Humano | No medido |
| Diversidad de criterios | Implementada (lab + UI); hipótesis organizacional pendiente de humanos |

### 7.5 Artefactos

- `results/v3/eval_all.csv`, `summary_*.csv`, `memory_curve.csv`
- `charts/v3/economic_impact_v3.png`, `learning_curve_v3.png`
- `experiences_train_v3.json`, `security_audit_v3.json`

---

## 8. Comparador de criterios y experiencias (NUEVO — central)

### 8.1 Qué implementa

| Requisito | Implementación |
|---|---|
| Perfiles individuales | `CriterionProfile` en `flowiq_core/criteria.py` |
| Objetivos operativos | continuity / cost / compliance / balanced |
| Propuestas alternativas | `propose_for_profile` |
| Razonamiento individual | `reasoning.steps` + criterio + hard constraints |
| Mismo simulador/optimizador | `observe` + `replay` + `policy_ortools` |
| Normalización por contexto | `score_strategy` con pesos del perfil |
| Estrategias superiores / tradeoffs | `compare_strategies` |
| Experiencias +/− | `new_knowledge`, memoria colectiva borrador |
| Aplicabilidad | condiciones + `stops_being_applicable_when` |
| Versionado / supersesión | `version_tag`, política explícita de reemplazo |
| Sin ranking de ingenieros | `no_engineer_ranking: true` |
| Preferencias ≠ restricciones | `HardConstraints` vs pesos soft |
| Perfiles SIMULADOS | disclaimer obligatorio |

### 8.2 Perfiles simulados (no son personas)

| ID | Etiqueta | Objetivo | Particularidad |
|---|---|---|---|
| `sim_continuity` | Perfil-Sim Continuidad | continuity | Umbral bajo; modelo noche |
| `sim_cost` | Perfil-Sim Costo | cost | Umbral alto; media escalar |
| `sim_conservative` | Perfil-Sim Conservador | compliance | Sin memoria; abstiene |
| `sim_explorer` | Perfil-Sim Explorador | balanced | Memoria **sin** filtro |

### 8.3 Resultados lab del comparador

**Escenario A_mejora (lab 0):**

| Perfil | Estrategia | Costo+pend. | Idle |
|---|---|---:|---:|
| Continuidad | unload 0.5 + noche 1.2 | 1 500 012 | 137.25 |
| Costo | unload 0.831 (media) | 1 505 708 | 137.25 |
| Conservador | KEEP | 1 570 460 | 139.50 |
| Explorador | unload 0.5 + noche 1.2 | 1 500 012 | 137.25 |

- Mejora potencial **retrospectiva histórica** vs baseline: USD 68 448 (~4.36 %) — **no usar como claim de demo**
- Demo vigente (replay prospectivo t_diag): neto **−2 000 USD** (sin ganancia justificable al diagnosticar)  
- Mejor por costo: `sim_continuity`

**Escenario C_sin_mejora (lab 17):**

- Tradeoff detectado: mejor costo ≠ mejor continuidad  
- Mensaje UI: *no hay una única estrategia superior; depende del objetivo autorizado*  
- Mejora potencial 0 % (modelo adecuado)

### 8.4 API

| Endpoint | Función |
|---|---|
| `GET /api/criteria/profiles` | Catálogo + disclaimer |
| `GET /api/criteria/compare/{id}` | Paquete precomputado |
| `POST /api/criteria/compare` | Reejecución live (mismo OR-Tools) |

### 8.5 UI — sección dedicada

Componente: `web/components/CriteriaComparator.tsx`  
Ubicación: franja completa entre el workspace de 3 columnas y la evidencia científica.

Muestra los **10 puntos** pedidos:

1. Información compartida  
2. Criterio distinto por perfil  
3. Estrategia propuesta  
4. Resultados (costo, idle, pendiente)  
5. Restricciones respetadas  
6. Conocimiento nuevo (+/−)  
7. Qué investigar  
8. Cuándo deja de aplicar  
9. Mejora potencial futura  
10. Borradores a memoria colectiva  

Controles: seleccionar perfiles, override de objetivo (demo), **Reejecutar evaluación**.

---

## 9. Pantalla única — cómo se ve y qué carga

### 9.1 Layout

```
[ Header: FlowIQ · L17 · Org Exp A · escenario · LAB · motor · reset ]
[ KPI strip: desempeño · oportunidad · evidencia · oportunidades · validación ]
[ 23% Fuentes/contexto | 49% Investigación | 28% Asistente ]
[ Comparador de criterios y experiencias ]   ← central demo
[ Franja evidencia científica expandible ]
```

### 9.2 Columna izquierda — Fuentes

Carga desde `GET /api/sources`:

- Adjunto IV (REAL_PUBLIC)  
- Calibración VM (DERIVED)  
- TMS experimental — texto obligatorio: *«Avancargo/TMS compatible — adaptador experimental, integración real pendiente»*  
- Inventario / Planificación / ERP / Memoria  

También: contexto operativo del escenario + evidencias de descarga expandibles (`unload_events_sample`).

### 9.3 Columna central — Investigación

Carga `GET /api/scenarios/{id}` + evaluaciones:

- Oportunidad detectada (clasificación ≠ hecho)  
- Gráfico previsto vs observado (Recharts)  
- Hipótesis a favor/en contra  
- Experiencias aplicables vs incompatibles (`bad_water`)  
- Modificación propuesta (`unload` / `unload_night`)  
- Botón **Evaluar mejora** → `POST /api/evaluations` (OR-Tools live) o precomputado  
- Tabla antes/después + estado solver  
- Decisiones: aprobar experimental / rechazar / pedir info / mantener  

### 9.4 Columna derecha — Criterio humano

- Chat **determinista** (`POST /api/chat`) sin LLM  
- Confirmación de observación humana mínima  
- Aprendizaje / decisión registrada  
- Preview de sharing (campos autorizados)

### 9.5 Escenarios demo

| ID | Lab | Comportamiento esperado |
|---|---|---|
| `A_mejora` | 0 | Candidate; mejora evaluable |
| `B_incompatible` | 3 | Muestra experiencia incompatible |
| `C_sin_mejora` | 17 | Abstención / none |

Paquete: `demo/precomputed/demo_bundle.json` (~39 KB).

---

## 10. API completa (contratos)

| Método | Ruta | Estado |
|---|---|---|
| GET | `/api/health` | OK |
| GET | `/api/scenarios` | OK |
| GET | `/api/scenarios/{id}` | OK |
| GET | `/api/sources` | OK |
| GET | `/api/context/{id}` | OK |
| GET | `/api/opportunities` | OK |
| GET | `/api/opportunities/{id}` | OK |
| POST | `/api/observations` | OK (borrador) |
| POST | `/api/evaluations` | OK (live OR-Tools) |
| GET | `/api/evaluations/{id}` | OK (precomputado) |
| POST | `/api/decisions` | OK (experimental only) |
| GET | `/api/experiences` | OK |
| POST | `/api/chat` | OK (determinista) |
| GET | `/api/research/results` | OK |
| POST | `/api/sharing/preview` | OK |
| POST | `/api/sharing/approve` | OK (no publica) |
| GET | `/api/criteria/profiles` | OK |
| GET | `/api/criteria/compare/{id}` | OK |
| POST | `/api/criteria/compare` | OK (live) |

---

## 11. Tests y calidad

| Suite | Resultado reciente |
|---|---|
| `tests/test_simulator.py` | Pass (heredado) |
| `tests/test_audit_fixes.py` | Pass |
| `tests/test_security.py` | Pass |
| `tests/test_optimizer_v3.py` | Pass (solver invocado) |
| `tests/test_criteria.py` | Pass (perfiles SIMULATED, tradeoffs) |
| Total orientativo | **18+** tests verdes |
| `pnpm build` / tsc web | Build previo OK; UI comparador tipada |

---

## 12. Investigación competitiva y científica

| Entregable | Estado |
|---|---|
| `RESEARCH_V3.md` | Hecho (fichas con límites) |
| `COMPETITIVE_MATRIX_V3.csv` | Hecho |
| Hallazgo clave | Avancargo ya publica módulo arena; diferencial FlowIQ = supuestos + mismo optimizador + aplicabilidad + **diversidad de criterios** |
| Desarrollo previo hackathon | **Pendiente de confirmar** con organización |
| Catálogo L17 | Confirmado en vertical Logística; demos 2+2 min |

---

## 13. Checklist Master Spec V3 — cobertura

Leyenda: ✅ hecho · 🟡 parcial · ❌ pendiente · N/A no aplicable aún

### Ciencia / lab

| Ítem | Estado |
|---|---|
| Preservar repo / ramas | ✅ |
| RESEARCH_V3 + matriz | ✅ |
| Adjunto IV hash + calibración reproducible | ✅ |
| Clasificación de datos | ✅ |
| TrueWorld vs Belief | ✅ |
| Fixes auditoría 7.1–7.11 | ✅ (7.1 V3; resto V2+V3) |
| OR-Tools en comparación principal | ✅ |
| Protocolo congelado + umbrales | ✅ |
| Piloto 24 escenarios A–F | ✅ |
| Curva memoria | ✅ |
| Colaboración org A/B campos | ✅ |
| Dictamen GO/NO-GO honesto | ✅ GO CONDICIONAL |
| −5 % económico | ❌ no alcanzado |
| Prueba humana H8 | ❌ N/A |

### Producto

| Ítem | Estado |
|---|---|
| Adaptadores experimentales | 🟡 contratos + estados UI |
| Modelo de eventos OCEL-like completo | 🟡 implícito en obs; no esquema OCEL pleno |
| Diccionario de datos | ✅ `DATA_DICTIONARY.csv` |
| Economía determinista | ✅ |
| Score explicable | ✅ |
| Conversacional con tools | 🟡 determinista (sin LLM provider) |
| Fallback sin LLM | ✅ |
| Pantalla única | ✅ |
| 3 escenarios demo | ✅ |
| Evaluar mejora live | ✅ |
| Evidencia científica en UI | ✅ |
| Modalidad local | ✅ |
| Despliegue Vercel backend solver | 🟡 doc; frontend sí / backend mejor fuera de serverless |
| Playwright E2E jurado | ❌ |
| Comparador de criterios (nuevo) | ✅ lab + API + UI |

### Inteligencia colectiva (nuevo requisito)

| Ítem | Estado |
|---|---|
| Perfiles de criterio | ✅ SIMULADOS |
| Objetivos configurables | ✅ |
| Alternativas de resolución | ✅ |
| Registro de razonamiento | ✅ |
| Comparación objetiva mismo solver | ✅ |
| Normalización por contexto | ✅ |
| Detección de superioridad / tradeoffs | ✅ |
| Experiencias +/− | ✅ |
| Aplicabilidad antes de reutilizar | ✅ (motor + UI) |
| Memoria colectiva versionada | 🟡 borradores + política; persistencia multi-sesión limitada |
| UI sección dedicada 10 puntos | ✅ |
| Evaluación con humanos reales | ❌ pendiente |

---

## 14. Qué afirma / no afirma ante el jurado

### Se puede afirmar

1. Hay datos públicos reales de fractura con procedencia verificable.  
2. El laboratorio separa mundo verdadero de modelo operativo.  
3. OR-Tools se ejecuta de verdad en el planificador.  
4. FlowIQ puede abstenerse (FP controlados vs memoria ingenua).  
5. Distintos **criterios simulados** sobre la misma evidencia producen estrategias distintas evaluadas con el mismo optimizador; a veces no hay un único óptimo (tradeoff costo vs continuidad).  
6. Una estrategia posterior puede superar a la mejor conocida (política de supersesión).  
7. No se rankean ingenieros.

### No se puede afirmar

1. −5 % de costo industrial demostrado.  
2. Superioridad estable vs diagnóstico convencional C.  
3. Productividad humana −30 %.  
4. Validación de campo / VALIDATED_FIELD.  
5. Conexión real a Avancargo/SAP.  
6. Que los perfiles simulados sean ingenieros petroleros.

---

## 15. Cómo se arma el flujo demo (5 minutos sugeridos)

1. Fuentes + clasificación de datos.  
2. Escenario A: desviación unload.  
3. Hipótesis ≠ hechos; experiencia incompatible.  
4. Evaluar mejora (mismo OR-Tools).  
5. **Comparador de criterios:** cuatro perfiles, resultados distintos, tradeoff si aplica, memoria colectiva.  
6. Escenario C: abstención.  
7. Franja científica: E≈C económicamente; FP E=0; GO CONDICIONAL.  
8. Cierre: *El software calcula. El ingeniero valida. La organización aprende.*

Guión: `HACKATHON_DEMO_V3.md`.

---

## 16. Inventario de archivos clave

```
optimization/cpsat_planner.py
simulation/{world.py,model_v2.py}
flowiq_core/{improvement,experience,economics,scoring,criteria,security}.py
experiments/{run_lab_v3,run_criteria_compare,scenarios_v2}.py
adapters/sources.py
api/main.py
web/components/{Dashboard,CriteriaComparator,OpportunityPanel,...}.tsx
demo/precomputed/demo_bundle.json
results/v3/**  results/v3/criteria_compare/**
RESEARCH_V3.md  RESULTS_V3.md  GO_NO_GO_V3.md
EXPERIMENT_PROTOCOL_V3.md  ARCHITECTURE_V3.md  DEPLOYMENT.md
ESTADO_COMPLETO_FLOWIQ_V3.md  ← este documento
```

---

## 17. Qué falta priorizar (orden sugerido)

1. **Prueba humana breve** (2–4 participantes) midiendo tiempo y errores — desbloquea H8.  
2. **Playwright** del recorrido jurado (A → evaluar → comparador → C).  
3. Persistencia versionada de memoria colectiva entre sesiones (SQLite).  
4. Confirmar reglamento de **código previo** con Vaca Muerta Build.  
5. Backend de cálculo en servicio durable si hay demo remota (no solo laptop).  
6. Enriquecer eventos hacia OCEL mínimo solo si aporta a la narrativa.  
7. No invertir en “más UI” hasta tener al menos una medición humana.

---

## 18. Resumen ejecutivo en una frase

FlowIQ V3 es un laboratorio + demo local que **sí** ejecuta OR-Tools, **sí** distingue evidencia de hipótesis, **sí** controla falsos positivos, **sí** compara criterios humanos simulados con el mismo optimizador, y **aún no** demuestra ventaja económica de campo ni productividad humana — por eso el dictamen sigue siendo **GO CONDICIONAL**, ahora con el comparador de criterios como momento central de demostración.
