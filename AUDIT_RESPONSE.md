# Respuesta a la auditoría — etapa 2

Fecha: 2026-12-06. Rama: `research-l17-etapa2` (desde `research-l17` commit `66564c9`).

## Qué decía la auditoría

El laboratorio V1 evaluaba **selección de políticas de despacho**, no la hipótesis de FlowIQ como capa que mejora el **modelo operativo** que alimenta herramientas existentes.

## Qué se preservó

| Componente | Ubicación | Acción |
|---|---|---|
| Resultados V1 | `results/v1/`, `charts/v1/`, `RESULTS.md`, `GO_NO_GO.md` | Conservados como evidencia histórica |
| Adjunto IV / calibración | `data/` | Reutilizado |
| Investigación competitiva | `INDUSTRY_RESEARCH.md`, `COMPETITIVE_MATRIX.csv` | Reutilizada |
| Simulador V1 | `simulation/model.py` | Conservado; **no** es el motor V2 |
| Seguridad org | `flowiq_core/security.py` | Reutilizada |
| Experiencias V1 (`decide.py`) | `flowiq_core/decide.py` | Histórico; V2 usa `improvement.py` |

## Qué se corrigió / reemplazó

| Hallazgo | Corrección |
|---|---|
| Hipótesis mal planteada | `HYPOTHESIS_V2.md` — mejora de supuestos, no elegir `none/rules/rolling` |
| Fuga temporal (duración futura) | Observaciones `as_of(t)`; starts sin `duration_h` |
| Pedidos duplicados | Coalesce + descuento de tránsito/pendientes |
| Ciclo de camión incompleto | Retorno explícito al depósito |
| Set “activo” durante pausa | `set_interrupted` / `set_busy`; horas de interrupción en el evento |
| Adelanto = demora | `advance` no suma interrupción |
| Trabajo pendiente ignorado | `stages_pending` + costo de pendiente |
| Creencia unload sin efecto | Buffer de reposición depende de `believed_cycle_h` (usa unload creído) |
| Sin optimizador/replay serio | Mismo `policy_rolling` antes/después + seed fija de shocks |
| Mundos mezclados | `TrueWorld` vs `OperationalBelief` |

Detalle técnico: `SIMULATOR_FIXES.md`. Tests: `tests/test_audit_fixes.py` (8/8).

## Qué no implica V1

Los empates V1 contra el horizonte móvil **no** refutan FlowIQ-producto. Tampoco lo demuestran. Quedan archivados.
