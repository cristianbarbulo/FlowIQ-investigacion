# TEMPORAL_REPLAY_VALIDATION

## Problema

El replay V3 histórico reiniciaba desde t=0 con el belief modificado. Eso permite **ahorros retrospectivos** previos al diagnóstico (t_diag=36 h).

## Corrección

`SandLogisticsSimV2` acepta `belief_change_at=(t, new_belief)`:

1. Estado común con belief original hasta t.
2. Continuación con belief original **o** modificado.
3. Misma semilla → mismas perturbaciones exógenas de TrueWorld.
4. Métrica `cost_after_intervention_usd` + `pending_penalty_usd` para evaluación prospectiva.

## Uso

- Comparaciones históricas V3 (`results/v3/`) se conservan intactas.
- Evaluación post-fix usa held-out + métrica prospectiva (`results/final/`).

## Tests

`tests/test_temporal_verifier.py`
