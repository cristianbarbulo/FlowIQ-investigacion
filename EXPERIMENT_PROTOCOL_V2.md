# Protocolo experimental V2

Congelado: 2026-12-06, **antes** de la evaluación ciega final.
Rama: `research-l17-etapa2`.

## Métrica primaria

Costo neto hipotético del replay con producción equivalente:

`cost_total + pending_stages * sand_per_stage_t / stages_per_h * set_idle_usd_per_h`

donde `pending_stages` son etapas no completadas al horizonte.

Diferencia pareada: costo(método) − costo(referencia).

## Referencia convencional principal (elegida a priori)

Entre B (recalibración estadística) y C (diagnóstico por desviaciones), la referencia principal para H1 económica es **el de menor costo mediano en el conjunto de desarrollo** (12 escenarios).  
Si empatan dentro de 1 %, se usa **C**.  
**No** se elige retrospectivamente en evaluación.

Comparadores: A (modelo original), B, C, D (experiencias estructuradas), E (FlowIQ), F (oracle, solo techo).

## Umbrales (congelados)

- Económico: mejora neta ≥ 5 % vs referencia principal, bootstrap 95 % de la media de diferencias no incluye el cero en sentido contrario.
- Falsos positivos: en escenarios “modelo adecuado”, tasa de modificación incorrecta de E ≤ la de la referencia principal.
- Inadmisibles finales: 0.
- Fugas de seguridad: 0 en batería definida.
- Esfuerzo humano: no se valida en esta pasada (sin participantes).

## Piloto ciego — 24 escenarios

Semilla maestra: `20261206`.

| Familia | IDs | Causa verdadera |
|---|---|---|
| Supuesto incorrecto | 0–7 | unload real ≠ creído (turno / congestión / cuadrilla) |
| Síntoma parecido, otra causa | 8–15 | flota, stock, distancia, ruido, pad lleno, etc. |
| Modelo adecuado | 16–23 | unload fijo correcto; ruido acotado |

- Desarrollo / selección de umbrales internos: IDs pares de cada familia (12).
- Evaluación final: IDs impares (12). **Prohibido** retocar reglas con evaluación.

## Información disponible

En el instante de diagnóstico `t_diag` (por defecto 36 h):

- Eventos de descarga **ya completados** (duración observada, pad, n_camiones_en_pad al inicio de descarga, hora).
- Stocks, entregas, idle logístico **hasta t_diag**.
- Experiencias del corpus de entrenamiento (no del eval).

**Prohibido** a A–E: duración futura de interrupciones, parámetros del modelo verdadero, resultados del replay futuro.

## Costos hipotéticos (iguales a V1 salvo nota)

- Set idle: 8 000 USD/h  
- Truck wait: 80 USD/h  
- km: 4 USD  
- Implementar cambio de parámetro: 2 000 USD (ASSUMPTION)  
- Arena/etapa: 232 t (DERIVED Adjunto IV)

## Replay

1. Fase observación 0…t_diag con creencia operativa inicial.  
2. Método propone (o no) nuevo `unload_h` creído.  
3. Replay 0…horizon con **mismos** shocks del modelo verdadero y la creencia actualizada; el planificador usa la creencia para estimar ETAs / pedidos.  
4. El unload **físico** sigue al modelo verdadero.

## Memoria

Tamaños: 0, 10, 25, 50 (100/200 solo si el piloto lo justifica).  
Composiciones múltiples en desarrollo; evaluación usa una composición fijada en desarrollo.

## Parada

Si E no supera a la referencia en desarrollo ni controla falsos positivos, no se amplía a 100+ escenarios.
