# Limitaciones V2

1. Un solo parámetro (`unload_h` escalar) no representa bien congestión ni ventanas de cuadrilla.
2. La “recalibración” a un único número puede ser un parche incorrecto aunque el síntoma sea real.
3. 12 escenarios de evaluación: potencia estadística baja.
4. Costos y costo de implementación hipotéticos.
5. Sin medición humana → vía 30 % esfuerzo **no validada**.
6. El planificador sigue siendo una política rolling simple, no un MIP OR-Tools en cada tick.
7. Colaboración externa casi sin efecto en esta batería.
8. No hay datos privados de operador ni GPS real.
9. Código de investigación ≠ producto de hackathon; revisar reglas de desarrollo previo.
