# Hipótesis V2 — FlowIQ como motor de mejora del modelo operativo

Fecha de cierre: 2026-12-06, rama `research-l17-etapa2`.

## Qué se corrige respecto de V1

La etapa 1 midió si FlowIQ elegía mejor entre políticas de despacho (`none` / `rules` / `rolling`). Eso **no** es la hipótesis de producto. Esos resultados quedan en `results/v1/` y `RESULTS.md` como evidencia histórica de esa pregunta distinta. No refutan ni confirman FlowIQ.

## Hipótesis principal

**H0.** Un diagnóstico convencional competitivo (recalibración estadística + análisis de desviaciones, con o sin recuperación estructurada de experiencias), alimentando el **mismo** optimizador/planificador, iguala o supera a FlowIQ en detectar y corregir supuestos operativos incorrectos.

**H1.** FlowIQ (desviación → hipótesis → experiencias aplicables → modificación propuesta → replay con la misma herramienta) logra al menos una de:

- **Vía económica:** ≥ 5 % menos costo neto pareado vs el mejor de B–D, con producción equivalente (o penalización explícita del trabajo pendiente), tras descontar el costo de implementar el cambio.
- **Vía humana:** ≥ 30 % menos tiempo activo de investigación, sin deterioro económico > 2 %. **No se declara validada sin medición humana.**

## Unidad de análisis

Una **oportunidad de mejora del modelo operativo**: un parámetro o restricción que el software usa y que puede estar mal, incompleto o desactualizado respecto del entorno.

Primera prueba: **tiempo de descarga de arena** (`unload_h`).

## Separación de mundos

| Modelo | Quién lo ve | Contenido |
|---|---|---|
| Verdadero experimental | Solo el evaluador | Genera tiempos reales, congestión, turnos, shocks |
| Operativo disponible | Planificador y métodos A–E | Parámetros creídos (p. ej. unload fijo 0.5 h) |

FlowIQ **nunca** lee el modelo verdadero.

## Qué no se afirma

- Que V1 demostró fracaso del producto.
- Que superar a un optimizador es el objetivo.
- Que un resultado de laboratorio es validación de campo.
- Que el LLM puede editar el modelo operativo.
