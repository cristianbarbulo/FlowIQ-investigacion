# EXPERIMENT_PROTOCOL V3

Fecha de congelamiento: 2026-12-06.  
Rama: `research-l17-v3`.  
Hereda V2; no altera umbrales retrospectivamente.

## Hipótesis activas (H1–H9)

Ver Master Spec §5. Congeladas antes de evaluar.

## Correcciones de auditoría obligatorias en V3

1. El optimizador OR-Tools (CP-SAT / MIP) se invoca en el bucle de planificación de todos los métodos A–F.
2. Decisiones usan solo observaciones `as_of(t_diag)`.
3. Costo terminal incluye trabajo pendiente.
4. Pedidos coalescidos; tránsito y pendientes descontados.
5. Ciclo de camión ida–descarga–retorno.
6. Ablación D vs E: mismo corpus, ranking, desempate y presupuesto; solo cambia el filtro de aplicabilidad.
7. Curva de memoria: tamaños efectivos exactos; evaluación independiente.
8. Esfuerzo humano: no se declara −30 % sin prueba con personas; solo métricas computacionales.
9. Colaboración externa: no circular; material distinto rechazado.
10. Gateway de campos autorizados estricto.
11. Mejora = cambio del modelo operativo (`OperationalBelief`), no cambio de algoritmo de despacho.

## Diseño experimental

- 24 escenarios (mismos IDs que V2): 8 wrong_assumption, 8 alt_cause, 8 adequate.
- Split: pares = desarrollo; impares = evaluación.
- `t_diag = 36 h`. Horizonte 72 h. Semilla base `20261206`.
- Belief inicial: `unload_h = 0.5` (ASSUMPTION). Arena/etapa: mediana Adjunto IV DERIVED (~232 t).

## Comparadores (mismo planner OR-Tools)

| Código | Método |
|---|---|
| A | Modelo original (sin recalibración) |
| B | Recalibración estadística (media) |
| C | Diagnóstico por eventos/patrones |
| D | Memoria estructurada sin filtro duro |
| E | FlowIQ (eventos + aplicabilidad + abstención) |
| F | Oracle (techo; no competidor comercial) |

## Optimizador

- Formulación: asignación entera depósito→pad con CP-SAT (OR-Tools).
- Mismos costos/restricciones antes y después del cambio de belief.
- Estados reportados: OPTIMAL / FEASIBLE / INFEASIBLE / UNKNOWN / TIME_LIMIT.

## Umbrales (congelados)

- Económico: mediana de costo con pendiente de E ≤ −5 % vs referencia (mejor de B/C en desarrollo), con IC bootstrap del delta media < 0.
- Humanos: −30 % tiempo activo — **no evaluable sin sujetos**; reportar N/A.
- FP en familia adequate: E ≤ 0 en evaluación.
- 0 recomendaciones finales inadmisibles en batería; 0 fugas de org.
- Memoria: reportar beneficio marginal; no exigir mejora monótona.

## Métrica primaria

`cost_with_pending_usd` (incluye etapas pendientes).

## Clasificación de datos

- Adjunto IV: REAL_PUBLIC.
- Estadísticos de calibración: DERIVED.
- Costos USD/h: ASSUMPTION.
- Eventos TMS del lab: SIMULATED.
- Resultados de métodos: VALIDATED_EXPERIMENTAL (laboratorio, no campo).

## Veredicto

GO / GO CONDICIONAL / NO-GO según Master Spec §60. No declarar GO solo porque la UI funciona.
