# Resultados V2 — motor de mejora de supuestos

Fecha: 2026-12-06. Protocolo: `EXPERIMENT_PROTOCOL_V2.md`.  
Datos: `results/v2/`. Gráficos: `charts/v2/`.  
Referencia principal (criterio a priori sobre desarrollo): **C_events**.

## Diseño ejecutado

- 24 escenarios (8 wrong / 8 alt / 8 adequate); eval = IDs impares (12).
- Diagnóstico con observaciones ≤ 36 h.
- Replay 0–72 h, misma semilla de shocks, misma política `rolling`.
- Tests de auditoría: 8/8.

## Evaluación (split eval)

| Método | Costo mediano | Δ% med vs C | Bootstrap media Δ | FP rate | detect_ok |
|---|---:|---:|---|---:|---:|
| A original | 1 475 200 | ~0 | [−4.3k, −0.2k] | 0 | 0.67 |
| B estadístico | 1 475 200 | ~0 | [−12.9k, −0.2k] | 0 | 0.75 |
| C eventos | 1 477 200 | 0 | — | 0 | **1.00** |
| D estructurado | 1 491 593 | +0.88 | [+8.0k, +20.5k] | **0.33** | 0.33 |
| E FlowIQ | 1 475 200 | ~0 | [−3.8k, −0.1k] | **0** | 0.75 |
| F oracle | 1 481 356 | ~0 | [0, +7.4k] | 0 | 1.00 |

Criterio económico −5 % vs C: **no cumplido**.

## Por familia (eval)

- **wrong_assumption:** C cambia en 4/4; E solo en 1/4 (shift_slow). En congestion/crew, C “corrige” con un escalar y a veces **empeora** el costo; E más conservador queda más barato por no implementar un parche malo.
- **alt_cause:** B/C/E no cambian unload (correcto). D cambia siempre → error.
- **adequate:** B/C/E sin falsos positivos. D: FP = 1.0.

## Memoria y colaboración

- Curva 0/10/25/50: sin ventaja económica estable de E sobre C (`charts/v2/learning_curve_v2.png`).
- Experiencia externa relevante: diferencia media ~116 USD vs sin externa — **irrelevante**.
- Externa incompatible: rechazada / sin degradar respecto de B_sin.
- Aislamiento privado y bloqueo de `price`: OK.

## Lectura

1. FlowIQ **sí** detectó una oportunidad real (turno) y **evitó** falsos positivos que D comete.
2. **No** detectó mejor que el diagnóstico convencional C (C 100 % vs E 25 % en wrong_assumption).
3. Las propuestas **no** mejoraron de forma estable el costo del mismo planificador (+/− ruido de implementación).
4. El filtro de aplicabilidad **sí** aporta frente a memoria ingenua (D).
5. Eso no alcanza el umbral económico del protocolo.
