# Guion 2+2 minutos

Verificar formato oficial del evento antes de presentar.

## Demo 2 min

0:00 — “No reemplazamos el TMS: mejoramos el conocimiento que usa el planificador.”  
0:20 — Fuentes: Adjunto IV REAL_PUBLIC + TMS experimental (ingest mock; integración real pendiente).  
0:40 — Escenario A: desviación unload; hipótesis ≠ hechos; candidato detectado.  
1:00 — Evaluar con el **mismo OR-Tools** en replay **prospectivo** (t_diag). Si neto ≤ 0, no hay mejora justificable — eso también es resultado.  
1:20 — Comparador de criterios: mismos datos, distintos objetivos; tradeoffs / abstenciones.  
1:40 — Escenario C: abstención. Held-out. Dictamen **GO CONDICIONAL**. Costos ASSUMPTION.

## Q&A 2 min

- ¿Por qué no −5%? Porque E no supera a C en costo en la eval V3; no forzamos el umbral.
- ¿Y el 4.36% / 68k? Era **retrospectivo desde t=0**. Con prospectivo en t_diag el neto de A es **−2000** (solo implementar).
- ¿Datos reales? Arena pública sí; logística de camiones SIMULATED.
- ¿Avancargo? Adaptador experimental, no API comercial.
- ¿Ranking de ingenieros? No: estrategias contextualizadas (perfiles SIMULATED).
- ¿El LLM inventa costos? No hay LLM cableado en el MVP; chat determinista + motor OR-Tools.
- ¿Memoria colectiva? SQLite local; sobrevive reinicio; experiencias versionables / supersesión.
