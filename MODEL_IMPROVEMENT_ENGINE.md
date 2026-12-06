# Motor de mejora del modelo operativo

Implementación: `flowiq_core/improvement.py`.

## Ciclo

1. Registrar creencia operativa (`OperationalBelief`).
2. Observar eventos hasta `t_diag` (sin futuro).
3. Comparar unload observado vs creído.
4. Detectar desviación / patrones (turno, congestión).
5. Recuperar experiencias (`ExperienceMemory`).
6. Filtrar aplicabilidad (material, tags, inadmisibles, “ya adequate”).
7. Proponer cambio de parámetro (no de código).
8. Replay con la **misma** política de despacho y mismos shocks.
9. Costo de implementación hipotético (2 000 USD).
10. Clasificar: `candidate` / `adequate` / `none` / `insufficient` / …

El LLM **no** modifica la creencia. Aquí no hay LLM en el loop.

## Oportunidad (campos)

Ver dataclass `Opportunity`: problema, parámetro, fuente, desviación, hipótesis, experiencias, diffs, faltantes, propuesta, incertidumbre, impacto, costo de implementación, estado, aplicabilidad, scores separados.
