# LEARNING_ACROSS_CAMPAIGNS — Resultados P1

Protocolo: `LEARNING_ACROSS_CAMPAIGNS_PROTOCOL.md` (congelado).  
Corrida: 12 seeds × 10 campañas × 6 métodos = 720 filas, 22.6 s en Mac, mismo planner OR-Tools (CP-SAT, ~70 llamadas por campaña) para A–F.  
Datos: `results/final/learning_across_campaigns.csv`, `results/final/learning_across_campaigns_summary.json`. Gráfico: `charts/v3/learning_across_campaigns.png` (datos reales, sin suavizar).  
Todos los USD son hipotéticos del simulador.

## Veredicto corto

**E no supera a B y C de forma demostrable.** Resultado mixto, con efecto absoluto muy pequeño:

- E vs A: −15.5 K USD por secuencia de 10 campañas (−0.10 %), **IC95 incluye 0** → no demostrado.
- E vs B: −22.5 K (E mejor), IC95 incluye 0 → **no significativo**.
- E vs C: **+5.5 K (E peor)**, IC95 incluye 0 → C es igual o ligeramente mejor; no se puede afirmar que la memoria + aplicabilidad aporte sobre el diagnóstico por eventos.
- E vs D (ablación del filtro): −14.5 K, IC95 [−32.0 K, −2.5 K] (k≥2) → **única comparación significativa a favor de E**: el filtro de aplicabilidad evita parte del daño de D.
- F (oracle) sí gana de forma clara a A (−113 K desde k≥2, 12/12 seeds): hay valor que capturar, ningún método realizable captura más de ~16 % del techo.

## Costo acumulado por método (media de 12 seeds, 10 campañas)

| Método | Costo acumulado (USD) | Δ vs A | % vs A |
|---|---:|---:|---:|
| A sin aprendizaje | 15 337 204 | 0 | 0.00 % |
| B recalibración estadística | 15 344 213 | +7 009 | +0.05 % |
| C diagnóstico eventos | 15 316 260 | −20 944 | −0.14 % |
| D structured sin filtro | 15 336 266 | −938 | −0.01 % |
| **E FlowIQ** | **15 321 734** | **−15 470** | **−0.10 %** |
| F oracle (referencia, no realizable) | 15 207 417 | −129 787 | −0.85 % |

Las diferencias entre métodos son <1 % del costo total: el costo está dominado por la penalidad de etapas pendientes (ver `ECONOMIC_UNIT_VALIDATION.md`). En el panel izquierdo del gráfico las curvas casi se superponen por esa razón; el panel derecho muestra el ahorro acumulado vs A, que es donde se ve la diferencia (y donde B termina por debajo de A y la banda de E cruza el 0).

## Comparaciones pareadas (delta = costo(m1) − costo(m2); negativo favorece a m1)

Ventana k≥2 (campañas con historial), bootstrap por seed:

| Par | Δ medio por secuencia | IC95 | Mejor en seeds | Mejor / peor / igual (campañas) |
|---|---:|---|---:|---|
| E − A | −17 470 | [−64 124, +12 584] | 3/12 | 15 / 59 / 34 |
| E − B | −23 646 | [−74 378, +8 525] | 4/12 | 22 / 44 / 42 |
| E − C | +5 474 | [−38 051, +49 207] | 5/12 | 37 / 17 / 54 |
| E − D | −14 532 | [−32 049, −2 534] | 6/12 | 13 / 13 / 82 |
| C − A | −22 944 | [−71 869, +17 007] | 4/12 | 22 / 67 / 19 |
| B − A | +6 176 | [−7 078, +19 561] | 2/12 | 9 / 34 / 65 |
| D − A | −2 938 | [−30 020, +18 946] | 3/12 | 12 / 70 / 26 |
| F − A | −113 171 | [−161 637, −67 829] | 12/12 | 51 / 9 / 48 |

La media es engañosa: la distribución es muy asimétrica. Mediana por seed del delta de la secuencia completa: E−A = **+12 K** (E peor que A en la mediana), C−A = +11 K, D−A = +12 K. Casi todas las campañas pierden los 2 000 USD de implementación (o más) y unas pocas ganan mucho.

## Dónde se gana y dónde se pierde

Delta medio por secuencia vs A según el trait del sitio (4 seeds cada uno; negativo = mejor que A):

| Trait | B | C | D | E | F |
|---|---:|---:|---:|---:|---:|
| shift_slow | +16 028 | **−85 631** | −27 313 | −69 909 | −264 068 |
| congestion | +1 500 | +11 299 | +13 000 | +12 000 | −38 646 |
| crew_change | +3 500 | +11 500 | +11 500 | +11 500 | −86 647 |

- **El aprendizaje solo rinde con shift_slow** (el único mecanismo que el belief representa: `unload_night_h`). En campañas shift_slow con k≥2, beneficio medio vs A: E +20.3 K, C +18.2 K, B +17.7 K, D +12.4 K, F +54.7 K.
- **congestion y crew_change**: ningún método aprende un belief útil; el modelo operativo no representa congestión por camiones ni ventanas de crew. En esos sitios todos los métodos que cambian el belief pierden ~+11 a +13 K vs A en la secuencia (costo de implementación + priors de shift mal aplicados). Esto es un límite del modelo operativo, no de la memoria.
- E y C: en shift_slow E gana a C solo por 2 K en campañas k≥2 (20.3 K vs 18.2 K), pero C gana mucho más en el total del trait porque una seed puntual (seed 9, C−A = −127 K) tuvo diagnósticos de eventos agrupados que acertaron el turno repetidamente. Es una seed; no se generaliza.

## Beneficio marginal de memoria

- `marginal_memory_benefit_vs_A` por campaña (k≥2; A − método, incluye implementación y regresión física): media E +1 941 USD, C +2 549, D +326, B −686, F +12 575. **La mediana de E, C y D es −2 000 USD** (la campaña típica solo paga la implementación sin ganar). Es decir, esencialmente cero frente a no aprender, con colas a favor en campañas shift_slow.
- **Memoria estructurada (D) sin filtro no aportó nada medible** (−0.9 K; 14 reusos correctos vs 20 incorrectos).
- **Memoria + aplicabilidad (E) reduce el daño de D** (−14.5 K, significativo), pero **no supera al diagnóstico por eventos agrupados (C)**. La memoria estructurada no tiene beneficio demostrado sobre simplemente reagrupar eventos pasados.
- Dónde la aplicabilidad sí funciona: `incompatible_material` (material `water`, 12 campañas): E 0 de falsos positivos y costo = A y = F; D tuvo 58 % de falsos positivos (−6.2 K vs A), C 67 % (−0.6 K), B 33 % (−10.4 K). Este es el único caso en el que el diseño de aplicabilidad hace exactamente lo que se espera.

## Reuso correcto / incorrecto

| Método | Reuso correcto | Reuso incorrecto | FP (todas las campañas) | FP en campañas sin necesidad de cambio |
|---|---:|---:|---:|---:|
| A | 0 | 0 | 0.00 | 0.00 |
| B | 0 | 25 | 0.12 | 0.29 |
| C | 19 | 41 | 0.25 | 0.63 |
| D | 14 | 20 | 0.21 | 0.52 |
| E | 17 | 20 | 0.14 | 0.35 |
| F | — | — | 0.00 | 0.00 |

E tiene menos reuso incorrecto que C (20 vs 41) y menos FP, pero ese menor reuso incorrecto no se tradujo en menor costo porque C también acierta más a menudo cuando el turno es el problema. **El 35 % de FP de E en campañas sin necesidad de cambio no es cero**: en `few_trucks`, `adequate_*` y `far` E aplicó priors de shift incorrectos.

## Negativos preservados (E)

- Peores campañas de E vs A: `adequate_noise` seed 9 C9 (+56.2 K), `few_trucks` seed 0 C5 (+50.9 K), `crew_change` seed 9 C10 (+49.1 K), `adequate_fixed` seed 3 C8 (+30.4 K), `adequate_noise` seed 3 C10 (+30.4 K). Patrón: un prior `shift_effect` con soporte 5/7 aplicado a una campaña que no es shift; la regla R-E3 lo revierte en t=36 pero el costo de las primeras 36 h bajo el prior malo ya está incurrido.
- E en `few_trucks`: −13.2 K vs A (4 campañas) por prior incorrecto + revert; en `crew_change` −2.7 K; en `adequate_*` −3.9 K y −9.6 K.
- `inadmissible` = 0 en las 720 filas (todos los métodos).
- Efecto espurio a no sobreinterpretar: en `far` (4 campañas), cambiar el belief mejoró +11.1 K para D y E por efecto colateral de un buffer mayor, aunque el mecanismo verdadero no es unload. No se cuenta como acierto del método.

## Costos de aprendizaje

- `learning_cost` medio por campaña: B 4.3 K, C 2.9 K, D 3.9 K, E 3.9 K, F 1.2 K. Cada cambio de belief cuesta 2 000 USD (supuesto), y la mayor parte del `learning_cost` es implementación + regresión física vs A por reusos incorrectos.
- Tiempo de cómputo: despreciable y equivalente (media por campaña: A 0.087 s, B 0.053 s, C 0.066 s, D 0.057 s, E 0.048 s, F 0.072 s). Las llamadas al solver son idénticas entre métodos (70.7 por campaña): el aprendizaje no costó solver adicional.

## Hallazgos honestos

1. **No hay evidencia de que FlowIQ (E) aprenda entre campañas mejor que B o C.** Delta vs B no significativo (E mejor en media), delta vs C no significativo (E peor en media).
2. **Aprender entre campañas rinde solo cuando el problema recurrente es representable por el belief (shift_slow)** y aun así el efecto es ≈ 20 K por campaña shift (≈ 1.3 % de esa campaña), menos de la mitad del techo del oracle (54.7 K).
3. **El filtro de aplicabilidad tiene valor demostrado** en la ablación E vs D y en el caso de material incompatible; no tiene valor demostrado frente a C.
4. **Un prior de recurrencia por voto de kind es un instrumento débil**: no sabe el tipo de la campaña entrante antes de observarla, y las campañas que no son del trait (4/10 aquí) generan reuso incorrecto. Con una mezcla distinta de campañas (más/menos recurrencia) el signo podría cambiar; no se exploró para no ajustar después de ver resultados.
5. **La mayor limitación es el modelo operativo** (solo `unload_h` / `unload_night_h`): congestión y crew_change no son representables, así que ninguna memoria puede capturarlas. Todo método realizable pierde frente a A en esos sitios.
6. Los resultados dependen de 12 seeds con trait fijo por seed (4 por trait); los IC son anchos. No se afirma productividad humana ni valor monetario real.

## Reproducir

```bash
PYTHONPATH=. .venv/bin/python experiments/run_learning_across_campaigns.py
```

Opciones de prueba: `--seeds N --campaigns M --tag _x` (no usar para la corrida oficial). `results/v3` no se lee ni se modifica.
