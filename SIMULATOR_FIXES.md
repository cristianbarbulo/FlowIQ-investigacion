# Correcciones del simulador (V2)

Archivo nuevo: `simulation/model_v2.py`. El V1 permanece intacto.

## Lista de fixes

1. **ObservationLog.as_of(t)** — oculta eventos futuros.
2. **disruption_starts** sin duración; **disruption_ends** la revelan al terminar.
3. **request_delivery** coalescida; `coverage_gap` descuenta tránsito y pendientes.
4. **Ciclo camión:** carga → viaje → descarga → retorno (km × 2).
5. **Locks** de depósito; slots de descarga por pad; `trucks_at_pad`.
6. **set_interrupt_h** contabilizado en la disrupción; distinto de idle logístico.
7. **advance** ≠ pause/delay.
8. **stages_pending** y `cost_with_pending_usd`.
9. **TrueWorld.true_unload_h** genera la física; **OperationalBelief.unload_h** alimenta el buffer.
10. **Masa** incluye tránsito.

## Tests asociados

`tests/test_audit_fixes.py` — un test por familia de hallazgo crítico.
