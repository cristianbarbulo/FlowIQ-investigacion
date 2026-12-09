# Pitch 2′ + 2′ — formato Sabrina (oficial)

## Demo 2 min

| Tiempo | Qué se ve | Qué se dice |
|--------|-----------|-------------|
| 0:00–0:20 | Laura · aviso | Son las 2:10. WhatsApp: el set no arranca martes, arranca jueves. Camiones ya en ruta (48→70–75 h, referencia Entre Ríos). Cuadrilla citada. Hoy Laura llama uno por uno. |
| 0:20–1:40 | 5 casos · timeline · A/B · motor | Elegí un caso → pegá el aviso → rojo/verde → **A histórico** vs **B OR-Tools+SimPy** (chip `48 CALLS OPTIMAL`) → Laura aplica → avisos. Caso “abstención” si preguntan honestidad. |
| 1:40–2:00 | Tags de fuente | Adjunto IV real. Viaje REFERENCE. Programa/flota SIMULATED. USD/h ASSUMPTION. No es TMS; VeLO ve la ruta, nosotros la ventana. |

Uno habla, otro maneja pantalla. Cero arquitectura.

## Q&A (≤30″)

- **¿Funciona o simulado?** Cada pasada corre SimPy + OR-Tools CP-SAT de verdad (solver_calls en UI). Simulado: programa/flota. Real: Adjunto IV. Referencia: viaje 48→70/75 h.
- **¿Datos?** Adjunto IV calibrado (~232 t/etapa) + REFERENCE viaje. Piloto pediría planilla del set + ETA transportista.
- **¿IA se equivoca?** No despacha. Si B no mejora, abstiene (el solver igual corrió). Decide Laura.
- **¿IA central?** El optimizador (CP-SAT) cuenta. Parser sin LLM. Sin chat en demo.
- **¿Quién adopta?** Coordinador de arena de operadora mediana.
- **¿Ya existe?** TMS mueve viajes. Nosotros reordenamos ventanas cuando cambia el programa.
