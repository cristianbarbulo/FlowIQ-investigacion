# ECONOMIC_UNIT_VALIDATION

Fecha: 2026-12-06.

## Hallazgo

Un protocolo anterior (etapa 2, ya archivado fuera de este árbol) documentaba:

`pending_stages * sand_per_stage_t / stages_per_h * set_idle_usd_per_h`

Eso es **incorrecto dimensionalmente** si se interpreta literal: introduce toneladas en una penalidad pensada en tiempo de set.

## Implementación real (V2/V3)

```text
pending_stage_usd = set_idle_usd_per_h * (24 / stages_per_day)
                 = 8000 USD/h * 3 h/etapa
                 = 24000 USD/etapa pendiente

cost_with_pending = cost_incurred + pending_stages * pending_stage_usd
cost_incurred     = idle_h*$/h + wait_h*$/h + km*$/km
```

Unidades: etapas × (h/etapa) × (USD/h) = USD. **Sin toneladas.**

Clasificación: ASSUMPTION de laboratorio.

## Separación contable

| Concepto | Campo | Naturaleza |
|---|---|---|
| Costo incurrido | `cost_usd` | Idle + espera + km observados |
| Penalidad por incumplimiento | `pending_penalty_usd` | Estimación al horizonte |
| Total de comparación | `cost_with_pending_usd` | Suma de ambos |

No confundir cash observado con penalidad estimada.

## Doble conteo

Idle de set y etapas pendientes miden fenómenos distintos (tiempo sin arena vs trabajo no terminado al corte). Se reportan por separado; el total los suma conscientemente como métrica primaria del protocolo.

## Sensibilidad

Los USD/h son hipotéticos. Ordenamientos entre métodos son más robustos que magnitudes absolutas. No usar los USD como evidencia de campo.
