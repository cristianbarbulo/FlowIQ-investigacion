# AUDIT_RESPONSE V3

Respuesta a hallazgos §7 del Master Spec.

| # | Hallazgo | Estado V3 |
|---|---|---|
| 7.1 | Optimizador no ejecutado | **Corregido** — `policy_ortools` + CP-SAT; 9857 llamadas en piloto |
| 7.2 | Fuga temporal | Corregido en V2 (`as_of`); tests vigentes |
| 7.3 | Producción desigual / pendiente | `cost_with_pending_usd` |
| 7.4 | Duplicación pedidos | Coalesce + tránsito/pendientes |
| 7.5 | Ciclos vehículos | Ida–descarga–retorno |
| 7.6 | Comparación memoria | D/E mismo corpus/ranking; solo filtro |
| 7.7 | Curva acumulativa | Tamaños efectivos 0/10/25/50/100 |
| 7.8 | Esfuerzo humano | Declarado N/A sin sujetos |
| 7.9 | Colaboración circular | Experiencia externa con material filtrable; precio bloqueado |
| 7.10 | Gateway superficial | SecurityGateway + campos autorizados |
| 7.11 | Modelo operativo fijo | **Corregido** — cambia `OperationalBelief`; mismo solver |

Verificación: `tests/test_audit_fixes.py`, `tests/test_optimizer_v3.py`.
