# TEMPORAL_REPLAY_VALIDATION

## Problema

El replay V3 histórico reiniciaba desde t=0 con el belief modificado. Eso permite **ahorros retrospectivos** previos al diagnóstico (t_diag=36 h). Ejemplo A_mejora lab0: neto retrospectivo 68 448 USD.

## Corrección

`SandLogisticsSimV2` acepta `belief_change_at=(t, new_belief)`:

1. Estado común con belief original hasta t.
2. Continuación con belief original **o** modificado.
3. Misma semilla → mismas perturbaciones exógenas de TrueWorld.
4. Métrica `cost_after_intervention_usd` + `pending_penalty_usd` para evaluación prospectiva.

## Resultado demo A (aceptación 2026-12-06)

| Modo | Neto (ASSUMPTION) | Etapas Δ |
|---|---|---|
| Retrospectivo t=0 (histórico) | +68 448 | +2 stages_done |
| Prospectivo t=36 (vigente) | **−2 000** | 0 |

Conclusión: el “ahorro” retrospectivo **no** se afirma en demo. API `/api/evaluations`, `demo_bundle` y comparador de criterios usan prospectivo.

## Uso

- `results/v3/` lab ciego: histórico intacto.
- Demo / aceptación / held-out post-fix: prospectivo (`results/final/`).

## Tests

`tests/test_temporal_verifier.py`
