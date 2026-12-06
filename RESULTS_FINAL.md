# RESULTS_FINAL

## Artefactos vigentes

- `results/v3/` — evaluación ciega V3 (referencia histórica del protocolo)
- `results/final/` — held-out post-corrección
- Dictamen: `GO_NO_GO_FINAL.md`

## V3 evaluación ciega

- Solver calls: 9857
- E Δ% vs C ≈ 0; FP E=0; detect_ok E=0.75 / C=1.00
- Umbral −5%: **no**

## Post-corrección (held-out nuevo)

Archivo: `results/final/heldout_summary.json`

- C detect_ok 1.00 FP 0.00
- E detect_ok 1.00 FP 0.00
- n=12 laboratorio; no extrapolar a campo

## Fallos documentados

`FAILURE_ANALYSIS.md` + `results/final/failure_cases_v3_eval.json`

## Comparador de criterios (demo A)

Mejora potencial laboratorio vs baseline ≈ 4.36% (ASSUMPTION tarifas) — escenario etiquetado, no promedio.

## Qué aporta cada capa

| Capa | Aporte medido |
|---|---|
| OR-Tools | Ejecución real; no superioridad económica automática |
| Filtro aplicabilidad | Reduce FP vs memoria ingenua |
| Híbrido C+E | Recupera recall de patrones en held-out |
| Personalización perfiles | Tradeoffs objetivo costo vs continuidad |
| Memoria SQLite | Persistencia verificada en test |
| LLM | Tools + fallback; sin cálculo económico |
