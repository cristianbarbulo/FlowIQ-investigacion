# RESULTS_FINAL

## Artefactos vigentes

- `results/v3/` — evaluación ciega V3 (referencia histórica del protocolo; replay retrospectivo)
- `results/final/` — held-out post-corrección + `acceptance_evidence.json`
- Dictamen: `GO_NO_GO_FINAL.md`
- Aceptación: `ACCEPTANCE_REPORT.md`

## V3 evaluación ciega (histórica)

- Solver calls: 9857
- E Δ% vs C ≈ 0; FP E=0; detect_ok E=0.75 / C=1.00
- Umbral −5%: **no**

## Post-corrección (held-out)

Archivo: `results/final/heldout_summary.json`

- C detect_ok 1.00 FP 0.00
- E detect_ok 1.00 FP 0.00
- n=12 laboratorio; no extrapolar a campo

## Demo A — replay prospectivo (vigente)

- t_diag = 36 h; `belief_change_at`
- Bruto prospectivo: **0**; neto: **−2000 USD** (costo de implementar)
- Cifra retrospectiva histórica 68 448 USD (~4.36%): **solo archivo histórico**, no claim de demo

## Fallos documentados

`FAILURE_ANALYSIS.md` + `results/final/failure_cases_v3_eval.json`

## Comparador de criterios (prospectivo)

`results/v3/criteria_compare/` regenerado con replay prospectivo. Potential improvement A ≈ **negativo** (implementación sin ganancia post t_diag).

## Qué aporta cada capa

| Capa | Aporte medido |
|---|---|
| OR-Tools | Ejecución real; no superioridad económica automática |
| Filtro aplicabilidad | Reduce FP vs memoria ingenua |
| Híbrido C+E | Recupera recall de patrones en held-out |
| Personalización perfiles | Tradeoffs / abstenciones bajo mismos datos |
| Memoria SQLite | Persistencia verificada tras reinicio |
| LLM | **No cableado**; solo fallback determinista |
