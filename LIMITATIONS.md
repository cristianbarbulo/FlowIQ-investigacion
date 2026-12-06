# Limitaciones

1. **Solo arena.** Agua y cuadrillas no están en el simulador.
2. **Costos hipotéticos.** 8 000 USD/h de set no es un dato de operador argentino.
3. **8 etapas/día** es ASSUMPTION; el Adjunto IV solo da calendario por pozo.
4. **Distancias y depósitos** inventados para el lab.
5. **Sin GPS, sin contratos, sin agendas reales.**
6. **OR-Tools** se usa en `baselines/optimizer.py`; la política C del experimento es un horizonte móvil simplificado por ticks, no un MIP en cada segundo.
7. **LLM conversacional** no forma parte de esta pasada experimental (el protocolo permite el experimento matemático sin LLM).
8. **Muestra pequeña:** 30 escenarios de evaluación.
9. **Colaboración externa** sin beneficio medido aquí.
10. **ReservoirIQ se eliminó** de este workspace; no mezclar hallazgos de E21/reservorios con L17.
