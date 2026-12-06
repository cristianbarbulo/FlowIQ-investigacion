# Resultados experimentales — FlowIQ L17

Fecha: 2026-12-06. Criterios congelados en `EXPERIMENT_PROTOCOL.md` antes de estas tablas.
Simulador verificado: `pytest` 7/7 OK (masa, capacidad, idle, seguridad).

## Datos reales

- Adjunto IV: 5 064 filas. Vaca Muerta (texto de formación) no convencional: 3 147.
- Calibración filtrada (n=2 871): **232 t/etapa** (p50), **40 etapas/pozo**, **22 días calendario/pozo**.
- Los días calendario **no** son tiempo productivo del set.

## Laboratorio

- 70 escenarios de entrenamiento → 280 experiencias (3 políticas + 1 incompatible por escenario).
- 30 escenarios de evaluación independientes.
- Costos en USD **hipotéticos** (8 000 USD/h set idle, etc.).

## Comparación de métodos (evaluación)

| Método | Costo mediano | Δ% vs C (mediana) | Bootstrap 95 % Δ costo | Inadmisibles |
|---|---:|---:|---|---:|
| A sin reoptimizar | 1 103 998 | +0,66 % | [−34k, +151k] | 0* |
| B reglas | 1 069 974 | +0,09 % | [−145k, +8k] | 0 |
| C horizonte móvil | 1 074 008 | 0 | — | 0 |
| D búsqueda estructurada | 1 103 998 | +0,66 % | [−34k, +157k] | 0 |
| E FlowIQ | 1 072 326 | ~0 % | [−143k, +2k] | 0 |

\*Tras corregir la carrera de stock en depósitos. Corrida previa tenía inadmisibles por bug; no se usan esos números.

**Criterio de −5 % de costo vs C: no se cumple.** El intervalo de E incluye el cero (y valores positivos).

D eligió la política `none` en los 30 escenarios (la experiencia más similar sin filtro). E eligió `rolling` (16) y `rules` (14), y descartó experiencias incompatibles (material agua / tag).

## Curva de memoria (solo E)

| Memoria | Costo mediano E | Queries medias | Rechazos medios |
|---:|---:|---:|---:|
| 0 | = C (fallback rolling) | 3 | 1 |
| 10 | peor que C | 10 | 6 |
| 25 | ≈ C | 10 | 1,3 |
| 50 | ≈ C | 10 | 1,1 |

No hay mejora monótona. Con poca memoria el sistema puede empeorar al recuperar mal.

## Colaboración

- Compartir experiencia limpia: permitido.
- Compartir con campo `price`: bloqueado.
- Lectura de memoria privada A por B: denegada.
- Beneficio marginal de experiencia externa en 10 escenarios B: **0** (mismo costo medio).

## Qué se demuestra y qué no

- El núcleo (memoria, aplicabilidad, aislamiento) **funciona** en laboratorio.
- No se demuestra ventaja económica ≥5 % ni reducción de esfuerzo ≥30 % frente a un horizonte móvil competente.
- Nonlinear y Seeq ya cubren partes de la tesis (ver investigación competitiva).
- No hay validación con ingenieros de campo ni datos privados de un operador.
