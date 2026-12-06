# Validación de baselines V2

## Métodos

| ID | Rol |
|---|---|
| A | Creencia original, sin cambio |
| B | Recalibración por media de unload |
| C | Diagnóstico por patrones (turno/congestión) — **referencia principal** (elegida en desarrollo por el criterio del protocolo) |
| D | Igual corpus que E, sin filtro de aplicabilidad |
| E | FlowIQ (patrones + filtro + guarda anti falso positivo) |
| F | Oracle (techo; ve el mecanismo verdadero) |

## Acoplamiento creencia → planificador

`coverage_gap_t` usa `believed_cycle_h` (incluye `unload_h` creído). Sin eso, cambiar el supuesto no podía afectar el costo (fallo detectado al primer replay V2 y corregido antes de congelar el veredicto).

## Producción equivalente

Métrica primaria: `cost_with_pending_usd` = costos operativos + etapas pendientes × tarifa hipotética.
