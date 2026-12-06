# RESULTS V3

Fecha: 2026-12-06.  
Protocolo: `EXPERIMENT_PROTOCOL_V3.md`.  
Optimizador: OR-Tools CP-SAT (`policy_ortools`) — **9857 llamadas** en el piloto completo.

## Resumen ejecutivo

| Criterio | Resultado |
|---|---|
| Solver realmente ejecutado | Sí (media ~68 llamadas/replay) |
| −5 % costo E vs referencia (C) | **No** (delta mediano ≈ 0 %) |
| FP E en adequate | **0** |
| FP D sin filtro | **0.33** |
| detect_ok E (eval) | **0.75** |
| detect_ok C (eval) | **1.00** |
| Productividad humana −30 % | **N/A** (sin sujetos) |
| Fugas org / precio compartido | Bloqueadas en auditoría |

## Evaluación (split impar, n=12)

Referencia elegida en desarrollo: `C_events`.

| Método | Costo mediano | Δ% vs ref | FP | detect_ok | solver calls (media) |
|---|---:|---:|---:|---:|---:|
| A_original | 1 467 232 | 0.0 | 0.00 | 0.67 | 68.1 |
| B_statistical | 1 467 232 | 0.0 | 0.00 | 0.75 | 68.1 |
| C_events | 1 469 230 | 0.0 | 0.00 | 1.00 | 68.1 |
| D_structured | 1 461 436 | −0.27 | 0.33 | 0.33 | 68.1 |
| E_flowiq | 1 467 232 | 0.0 | 0.00 | 0.75 | 68.1 |
| F_oracle | 1 466 112 | 0.0 | 0.00 | 1.00 | 68.1 |

Fuente: `results/v3/summary_eval.csv`, `results/v3/verdict_v3.json`.

## Interpretación

1. **H1 Detección:** respaldada parcialmente (E 75 % detect_ok; C 100 %).
2. **H4 Mejora del modelo + mismo optimizador:** el mecanismo técnico funciona (CP-SAT + belief), pero **no** hay ventaja económica ≥ 5 % frente a C.
3. **H6 Abstención:** respaldada (FP E = 0 vs D = 33 %).
4. **H5 Memoria:** el filtro aporta control de FP; la curva de costo no muestra superioridad económica clara vs diagnóstico convencional.
5. **H8 Humano:** no medido.
6. **Demo A:** escenario 0 produce oportunidad `candidate` con beneficio neto de laboratorio positivo en el paquete precomputado (tarifas ASSUMPTION).
7. **Demo C:** escenario 17 → `none`, beneficio 0 (abstención correcta).

## Calibración pública

- Adjunto IV: 5064 filas, SHA256 `89667938ced0fe4f…`
- Vaca Muerta calibración: n=2871, mediana arena/etapa **232.286 t** (DERIVED).

## Limitaciones

Ver `LIMITATIONS_V3.md`. Costos en USD son ASSUMPTION de laboratorio.
