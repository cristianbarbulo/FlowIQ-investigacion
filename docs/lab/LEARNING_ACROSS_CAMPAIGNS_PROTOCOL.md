# LEARNING_ACROSS_CAMPAIGNS — Protocolo P1 (CONGELADO)

Fecha de congelamiento: 2026-12-06 (antes de la corrida oficial de 12 seeds; solo se corrió un smoke de 3 seeds para verificar que el código ejecuta, sin cambios de reglas posteriores a verlo salvo la definición de `false_positive` y el nº de seeds, ver §10).  
Rama: `research-l17-v3`. Hereda `EXPERIMENT_PROTOCOL_V3.md`. No modifica `results/v3` ni los 24 escenarios V3.

## 1. Pregunta

¿Un método que acumula experiencia de campañas pasadas (misma operación, campañas independientes) arranca cada campaña nueva con un `OperationalBelief` mejor que uno que no aprende, y cuánto cuesta aprender mal (reuso incorrecto)?

Hipótesis (se reportan sin importar el signo):
- **P1-a**: B–E reducen costo acumulado vs A a partir de la campaña 2.
- **P1-b**: E (híbrido + memoria + aplicabilidad) supera a B y C (recalibración estadística / diagnóstico por eventos sin memoria estructurada).
- **P1-c**: el filtro de aplicabilidad (E vs D) reduce el reuso incorrecto.

## 2. Diseño de campañas

- Una **campaña** = simulación nueva desde `t=0`, horizonte 72 h, `Config(n_trucks=8)`, `default_plan(12)`, planner `policy_ortools` (CP-SAT) para **todos** los métodos.
- **Campañas independientes**: estado físico no se arrastra. Lo único que cruza campañas es la información que el método guardó (belief / experiencias / logs observados).
- **Secuencia por seed**: 12 seeds (`0..11`) × 10 campañas = 120 campañas × 6 métodos.
- **Familia recurrente del sitio (trait)** por seed: `TRAITS[seed % 3] = [shift_slow, congestion, crew_change]` (4 seeds por trait).
- Campaña 1 = familia trait. Campañas 2..10 = barajado (RNG por seed) del multiset fijo:
  `trait ×4, adequate_fixed, adequate_noise, incompatible_material, 1 de {few_trucks, far, low_stock}, 1 wrong ≠ trait`.
  Es decir 5/10 campañas repiten el problema del sitio, 1 es otro supuesto incorrecto, 4 son campañas donde cambiar el belief de descarga no corresponde.
- Jitter por campaña (fijado al generar, independiente del método): `shift_unload_h ~ U(1.0,1.4)`, `congestion_per_truck_h ~ U(0.28,0.45)`, `crew_window=(s,s+4)`, `s~U(22,30)`, `crew_unload_h ~ U(1.6,2.0)`, `n_trucks ∈ {3,4}`, `distance_scale ~ U(1.4,1.8)`, `depot_stock_scale ~ U(0.25,0.4)`; una interrupción `pause` (set aleatorio, inicio `U(18,26)` h, duración `U(3,5)` h).
- Seed de simulación = `20261206 + 50000 + 1000·seed + k`; no reutiliza seeds de V3.

### Familias (mecanismos `TrueWorld` existentes)

| Familia | Mecanismo `TrueWorld` | Material | `label_family` | ¿Requiere cambio de belief de descarga? |
|---|---|---|---|---|
| shift_slow | `shift_slow` | sand | wrong_assumption | sí |
| congestion | `congestion` | sand | wrong_assumption | sí |
| crew_change | `crew_change` (ventana 4 h) | sand | wrong_assumption | sí |
| adequate_fixed | `fixed` | sand | adequate | no |
| adequate_noise | `noise` sd 0.04 | sand | adequate | no |
| few_trucks / far / low_stock | idem V3 | sand | alt_cause | no |
| incompatible_material | `fixed` | **water** | adequate | no (experiencias de `sand` son incompatibles) |

## 3. Métodos (A–F)

Todos parten de `belief0 = OperationalBelief(unload_h=0.5)` en la campaña 1 y comparten el planner. Cambia solo el belief.

Cada método, en cada campaña k:
1. **Prior de inicio** (`t=0`): belief construido con historial autorizado de campañas `1..k-1` **del propio método**.
2. **Observación y diagnóstico en `t_diag=36 h`** con `ObservationLog.as_of(36)` de la campaña actual (diagnose_* de `flowiq_core/improvement.py`, partiendo del prior). Si el belief resultante difiere, el replay es **prospectivo** (`belief_change_at=(36, belief_post)`) desde `t=0`; el costo de la campaña es el de toda la corrida.
3. Al terminar la campaña, el método agrega a su historial (lo habilita para k+1).

| Método | Prior de inicio (k≥2) | Diagnóstico en t=36 | Memoria |
|---|---|---|---|
| **A** sin aprendizaje | `belief0` siempre | ninguno (nunca cambia) | no |
| **B** recalibración estadística acumulativa | `diagnose_statistical` sobre eventos de descarga **agrupados** de todas las campañas previas | `diagnose_statistical` | no |
| **C** diagnóstico por eventos/registros | `diagnose_events` sobre eventos agrupados de todas las campañas previas (turno, congestión, media) | `diagnose_events` | no |
| **D** structured sin filtro | `memory_prior(use_filter=False)` | `diagnose_structured` (memoria completa) | `ExperienceMemory` de proceso |
| **E** FlowIQ híbrido + memoria + aplicabilidad | `memory_prior(use_filter=True)` | `diagnose_flowiq(..., current_overrides={material})` sobre memoria validada + regla R-E3 | `ExperienceMemory` de proceso |
| **F** oracle (referencia) | belief calibrado con el mecanismo verdadero desde `t=0` | ninguno | no |

F usa `TrueWorld` y **no es un método realizable**; es techo experimental y solo lo ve el evaluador.

### `memory_prior` (D y E: mismo corpus, mismo voto, mismo desempate)

1. Corpus = experiencias guardadas por el método.
2. **Solo E** filtra por `applicability()` del motor (material, magnitud, stock, almacenamiento, `source_was_inadmissible`, tag `incompatible`) y descarta experiencias con tag `unvalidated` u `obsolete`. D no filtra.
3. Voto: agrupa por `context.kind`; kind dominante = mayor conteo, desempate por más reciente.
4. Se usa solo si `soporte ≥ 2` y `soporte / total ≥ 0.5`. Si el kind dominante es `modelo_adecuado` o la decisión es `keep` → prior = `belief0`.
5. Prior = decisión de la experiencia más reciente de ese kind (`unload_h`, `unload_night_h`).

Única diferencia D↔E en el prior: el filtro (ablación limpia). Diferencias D↔E en t=36: `diagnose_structured` sin filtro vs `diagnose_flowiq` (con aplicabilidad, guard de adecuado y R-E3).

### Regla R-E3 (solo E, congelada)

En `t_diag`, si hay prior ≠ `belief0` y el diagnóstico no propone cambio, E compara el MAE entre duración observada y belief (as_of 36): si `MAE(prior) > 0.20 h` y `MAE(prior) > MAE(belief0) + 0.05 h` → revierte a `belief0`. Usa solo datos de la campaña actual.

### Experiencias guardadas (D y E, idénticas en construcción)

Al terminar la campaña: `diagnose_events(obs_completa_de_la_campaña, belief0)`. Contexto: `kind`, `duration_h = |desvío|`, `n_active_sets=3`, `material`, `min_pad_storage_t=0`; decisión: `unload_h=..;unload_night_h=..` o `keep` (kind `modelo_adecuado`). Tag `unvalidated` si `MAE(decisión, obs_completa) > 0.20 h`. `observed = {cost_usd, inadmissible}`. Si `insufficient` no se guarda.

## 4. Regla de NO usar información futura

- El prior de la campaña k usa **solo** el historial de campañas `< k` del propio método (`assert` en el código). Nunca `TrueWorld`, nunca duraciones futuras de interrupciones, nunca logs de otros métodos.
- Diagnóstico intra-campaña: solo `as_of(36)`.
- `TrueWorld` solo lo leen el simulador (física), el oracle F y el evaluador (flags `false_positive`, `correct_reuse`).
- El contexto conocido al inicio de campaña por todos los métodos que lo usan: `material`. Solo E lo usa (D lo ignora por diseño; B/C son agnósticos de contexto).
- `results/v3` y la memoria colectiva SQLite **no se leen ni se escriben**.

## 5. Costos y métricas

- `cost_with_pending` = costo incurrido (idle + espera + km) + penalidad por etapas pendientes (`pending_stage_usd`) + `implement_cost`. USD hipotéticos del simulador (no son dinero real).
- `implement_cost` = 2 000 USD por cada cambio de belief efectivo: +1 si el prior ≠ `belief0` (configurar al inicio) y +1 si el belief en t=36 ≠ prior. F: solo el prior.
- `stages_done`, `stages_pending`, `set_interrupt_h` (exógeno, ≈ igual entre métodos), `solver_calls` (de la corrida final), `wall_s` (corrida final + diagnóstico del método; la corrida de observación es un prefijo de la final y no se cuenta aparte).
- `false_positive` = 1 si el método ≠ A cambió el belief (prior o final) en una campaña donde el oracle no pide cambio (adequate, alt_cause, incompatible_material).
- `correct_reuse` / `incorrect_reuse` = prior ≠ `belief0` y coincide / no coincide con el belief oracle de esa campaña (misma estructura día/noche; `|Δ unload_h| ≤ 0.15`; `|Δ night| ≤ 0.30`). En campañas donde el oracle no cambia, cualquier prior ≠ `belief0` es reuso incorrecto.
- `marginal_memory_benefit_vs_A` = `cost_with_pending(A) − cost_with_pending(método)` en la misma campaña/seed (positivo = mejor que A). Incluye todo lo que no sea A, no solo memoria: para D/E es el beneficio total del aprendizaje frente a no aprender.
- `learning_cost` = `implement_cost + max(0, costo_físico(método) − costo_físico(A))`: costo de cambiar el belief más la regresión física respecto de A (≥ 0). No se netea con ganancias; el neto está en `marginal_memory_benefit_vs_A`.
- Costo acumulado por seed = suma sobre campañas `1..k`; se reporta la media entre seeds.

## 6. Estadística

- Comparaciones pareadas por (seed, campaña); delta = costo(m1) − costo(m2) (negativo favorece a m1).
- Bootstrap (5 000 réplicas) **por seed completo** (cluster) sobre el delta total de la secuencia; IC95.
- Se reportan dos ventanas: `k≥1` y `k≥2` (esta última es la relevante para aprendizaje: en k=1 ningún método tiene historial).
- Criterio "E supera": IC95 del delta total (k≥2) enteramente < 0.
- Se reportan también victorias/derrotas por campaña y peores casos de E (negativos preservados).

## 7. Salidas

- `results/final/learning_across_campaigns.csv`
- `results/final/learning_across_campaigns_summary.json`
- `charts/v3/learning_across_campaigns.png` (datos reales; costo acumulado y ahorro acumulado vs A)
- `LEARNING_ACROSS_CAMPAIGNS_RESULTS.md`

Comando: `PYTHONPATH=. .venv/bin/python experiments/run_learning_across_campaigns.py`

## 8. Cambio mínimo al motor

`diagnose_flowiq` recibe el parámetro opcional `current_overrides` (default `None` ⇒ comportamiento idéntico a V3). Se usa solo para pasar el `material` real de la campaña, hoy fijo en `"sand"` dentro del motor.

## 9. Límites declarados de antemano

- Todo es simulación; USD hipotéticos. El efecto del belief de descarga sobre el costo total es pequeño frente a la penalidad por etapas pendientes (ver `ECONOMIC_UNIT_VALIDATION.md`); se espera efecto absoluto chico.
- El belief solo representa `unload_h` y `unload_night_h`: **no** puede representar ventanas de crew_change ni la congestión como función de camiones; esos aprendizajes quedan truncados por diseño del modelo operativo.
- `incompatible_material` es un único caso sintético (material etiquetado `water`, física igual a la creencia inicial).
- No hay sujetos humanos; no se afirma productividad.
- El prior por voto de kind no conoce el tipo de la campaña entrante antes de observarla; es un prior de recurrencia, no un clasificador.

## 10. Nota de transparencia sobre el congelamiento

Tras un smoke de 3 seeds (solo para verificar ejecución y trazabilidad) se hicieron exactamente dos ajustes antes de la corrida oficial: (i) `false_positive` pasó a contar también un prior incorrecto que se revierte dentro de la campaña (antes solo miraba el belief final); (ii) seeds 9 → 12 por poder estadístico (la corrida tarda segundos). Reglas de métodos, umbrales y secuencias no se tocaron.
