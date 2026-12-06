# GO / NO-GO V3

Fecha: 2026-12-06.  
Rama: `research-l17-v3`.

## Dictamen: GO CONDICIONAL

El laboratorio V3 demuestra el mecanismo correcto con evidencia reproducible:

- OR-Tools CP-SAT **se ejecuta** en el bucle de planificación (≥9 800 llamadas).
- La mejora se atribuye al **cambio de `OperationalBelief`**, no a un algoritmo distinto.
- El filtro de aplicabilidad controla falsos positivos (E FP=0 vs D FP=0.33).
- Hay escenarios de abstención válidos.

**No** se alcanza el umbral económico de −5 % frente al mejor diagnóstico convencional (C), ni se midió productividad humana.

## Respuestas §60 (síntesis)

1. Problema industrial respaldado: sí (L17 + Sentinel/Avancargo/Seeq como contexto competitivo).
2. Capacidades comerciales existentes: TMS, forecast de arena, inventario en tiempo real — **no** son el diferencial FlowIQ.
3. Información pública: Adjunto IV + calibración reproducible.
4. Falta: tiempos reales de descarga, costos contractuales, decisiones de ingenieros.
5–6. Real vs simulado: calibración REAL/DERIVED; logística SIMULATED.
7. Auditoría: fugas temporales y pendientes corregidos en V2; V3 añade solver real.
8. Optimizador ejecutado: **sí**.
9. Comparación justa: mismo planner A–F; ablación D/E sobre filtro.
10–12. Detecta / distingue / abstiene: parcial / parcial vía experiencias / sí en FP.
13–14. Mejora modelo + mismo optimizador: sí técnicamente; ventaja económica no ≥5 %.
15–16. Memoria: valor en FP; curva económica no decisiva.
17. Colaboración: gobernanza básica OK; beneficio operativo no demostrado.
18. Humano: no medido.
19. Costo producto: no justificado aún como optimizador superior; sí como capa de diagnóstico asistido.
20. Hipótesis débiles/rechazadas: superioridad económica automática; H8 pendiente.
21. Afirmable: mecanismo de mejora de supuestos + filtro + solver real + demo honesta.
22. No afirmable: −5 % costo de campo; superioridad vs C; eficacia industrial general.
23. Recomendación: continuar a hackathon como **GO CONDICIONAL** — demo de investigación operativa, no promesa de TMS mejor.

## Umbrales

| Umbral | Estado |
|---|---|
| −5 % costo | No |
| −30 % esfuerzo humano | N/A |
| FP controlados (E) | Sí |
| 0 fugas / precio bloqueado | Sí |
| Solver invocado | Sí |
