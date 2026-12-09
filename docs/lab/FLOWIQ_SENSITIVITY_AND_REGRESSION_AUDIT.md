# FLOWIQ — Auditoría de sensibilidad y regresión funcional

## Causa exacta de resultados idénticos (capturas 0,5 h vs 5 h)

Con el replay **prospectivo a `t_diag=36`**, cambiar solo `unload_h` / `unload_night_h` **no mueve** etapas, idle ni costo en el lab.

- La física de descarga la define `TrueWorld` (no la creencia).
- La creencia solo entra al planificador (ciclo / `coverage_gap` → pedidos OR-Tools).
- En escenarios del lab, con `t_change ≥ 6` esa intervención llega tarde: el planificador no recupera.

Verificación: `late_prospective.identical_ops = true` en `/api/evaluations`.

## Corrección aplicada (sin fabricar diferencias)

- Unload → **counterfactual operativo desde `t=0`** (`effective_intervention_t`).
- Palancas operativas (posiciones, escalón, stock, cuadrilla) → `t_diag` cuando no hay delta de unload.
- UI: **solo campos numéricos** (sin chat ni texto libre). Un botón Evaluar.

## Tabla de sensibilidad (lab A / escenario 0, extracto)

| Día h | Noche h | t | Etapas | Idle h | Costo prosp. | Neto (impl. 2k) |
|------:|--------:|--:|-------:|-------:|-------------:|----------------:|
| 0,5 | 1,15 | 0 | 21/13 | 137,25 | 1.500.196 | +72.520 |
| 2,0 | 2,0 | 0 | 21/13 | 136,25 | 1.491.508 | +81.208 |
| 5,0 | 4,0 | 0 | 22/12 | 133,75 | 1.445.708 | +127.008 |
| 0,5 | 1,15 | 36 | 19/15 | 140 | 1.072.412 | −2.000 |
| 5,0 | 4,0 | 36 | 19/15 | 140 | 1.072.412 | −2.000 |

Mesetas legítimas (no fabricar):

- Con `unload_night_h` fijo (p.ej. 1,15), variar solo el día **no** mueve costo/etapas: el régimen nocturno domina el ciclo creído.
- Diferencias claras: cambiar **noche** (1,15 → 4) o day **sin** modelo noche (0,5 → 5, night=None).

## Restricciones dominantes

1. Unload físico = TrueWorld.  
2. Intervención unload tardía inerte.  
3. CP-SAT OPTIMAL ≠ “el parámetro movió la operación”.  
4. Idle 140 h = suma de idle de sets en horizonte 72 h.

## Funcionalidades en pantalla única

| Capacidad | Estado |
|-----------|--------|
| Evaluación matemática OR-Tools/SimPy | Sí |
| Perfiles | Sí (radio) |
| Descarga día/noche | Sí (inputs) |
| Posiciones / escalón / stock / congestión / cuadrilla | Sí (inputs) |
| Memoria + predict (lectura) | Sí |
| Chat / texto libre | Fuera de UI (API intacta) |

## Pruebas

- `tests/test_sensitivity_battery.py` (≥300 casos parametrizados).  
- Playwright: `ux-case-workbench`, `ux-sensitivity`.  
- Browser: 0,5 h vs 5 h → netos/costos distintos.
