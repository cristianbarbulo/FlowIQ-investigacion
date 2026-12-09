# FAILURE_ANALYSIS

## Casos E falla / C acierta (evaluación V3, split impar)

Fuente histórica: `results/v3/eval_all.csv` (no reescribir).

| Scenario | Familia | Mecanismo | Causa |
|---|---|---|---|
| 1 | wrong_assumption | congestion | E exigía \|mean−belief\|≥0.15 y anulaba el cambio por patrón (`cong_corr` alto) |
| 5 | wrong_assumption | crew_change | Idem (C marcaba congestion/mean; E lo borraba) |
| 7 | wrong_assumption | congestion | Idem |

Detalle JSON: `results/final/failure_cases_v3_eval.json`.

## ¿La memoria condicionaba negativamente?

En estos tres casos las experiencias incompatibles/obsoletas se rechazaron correctamente. El fallo no fue el filtro: fue el **umbral de media aplicado después** de un diagnóstico por patrón válido.

## Corrección

Arquitectura híbrida en `diagnose_flowiq`:

- Diagnóstico por eventos (C) = referencia independiente.
- Si hay patrón `shift`/`congestion`, se conserva.
- Memoria solo enriquece; no anula el patrón.

Verificación documental en los mismos IDs (no cuenta como validación independiente): los tres pasan a `candidate` con `hybrid:keep_pattern_from_events`.

## Validación independiente post-fix

12 escenarios **held-out** nuevos (`experiments/scenarios_heldout.py`, semillas +9000).

Resultado (`results/final/heldout_summary.json`):

| Método | detect_ok | FP |
|---|---:|---:|
| C_events | 1.00 | 0.00 |
| E_flowiq | 1.00 | 0.00 |

No se afirma superioridad económica a partir de este held-out (n=12, laboratorio).
