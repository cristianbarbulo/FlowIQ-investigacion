# Registro de decisiones arquitectónicas

| ID | Decisión | Motivo | Alternativa descartada |
|---|---|---|---|
| AD-1 | OR-Tools CP-SAT como planner único A–F | Atribución al belief, no a otro algoritmo | Red neuronal / solver distinto por método |
| AD-2 | SimPy + TrueWorld oculto | Validación sin fuga | Oracle como competidor comercial |
| AD-3 | Penalidad pending = h×USD/h | Unidades coherentes | Fórmula V2 con toneladas (errónea) |
| AD-4 | belief_change_at para prospectiva | Evitar ahorro retrospectivo | Solo replay desde t=0 |
| AD-5 | Híbrido C⊂E en patrones | Memoria no debe anular eventos | E solo por media |
| AD-6 | Perfiles SIMULADOS | Sin identidad real | Ranking de ingenieros |
| AD-7 | SQLite local memoria | Persistencia demo sin cloud | Solo JSON en memoria RAM |
| AD-8 | LLM opcional + tools | Costos fuera del LLM | LLM como motor numérico |
| AD-9 | TMS mock JSONL | Integración visible sin credenciales | Fingir Avancargo conectado |
| AD-10 | Held-out post-fix | No revalidar sobre eval revelada | Tunear y re-reportar V3 eval |
