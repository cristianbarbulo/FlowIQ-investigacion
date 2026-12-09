# LIMITATIONS V3

1. La logística del laboratorio es **SIMULATED**; la calibración de arena proviene de Adjunto IV (REAL_PUBLIC → DERIVED).
2. El viaje 48→70/75 h Entre Ríos es **REFERENCE débil** (contexto de ventana); no escala las distancias lab del SimPy.
3. Costos USD/h son **ASSUMPTION**; no son tarifas contractuales.
4. No se midió productividad humana (H8).
5. Demo jurado (`demo-l17-jury`): cada pasada usa SimPy + OR-Tools en rama B; no es un TMS ni despacha solo.
4. No hay ventaja económica ≥ 5 % de E frente a C en el piloto de 24 escenarios.
5. El modelo de creencia sigue siendo paramétrico (unload / unload_night); no captura todas las causas alternativas.
6. OR-Tools planifica asignaciones depósito→pad; no es un TMS completo ni ruteo multi-día.
7. La UI de demo usa escenarios etiquetados; no representan el promedio del piloto.
8. Integraciones Avancargo/SAP son adaptadores experimentales — **integración real pendiente**.
9. Un piloto n=12 eval no valida campo.
10. Desarrollo previo para el hackathon: **pendiente de confirmación** con la organización (ver RESEARCH_V3).
