# GO / NO-GO V2

Fecha: 2026-12-06.

## Dictamen: GO CONDICIONAL

El laboratorio V2 **sí** prueba el mecanismo correcto (detectar/corregir supuestos del modelo operativo, no elegir políticas de despacho).  
**No** demuestra ventaja económica ≥ 5 % ni superioridad de detección frente al mejor diagnóstico convencional (C).

## Respuestas obligatorias

1. **¿Detectó oportunidades reales?** Sí, de forma parcial (p. ej. efecto turno).
2. **¿Mejor que los convencionales?** No en recall de wrong_assumption (C 100 %, E 25 %). Sí frente a D en falsos positivos (0 vs 33 %).
3. **¿Mejoraron el modelo operativo?** A veces; en congestion/crew un escalar no es el modelo correcto.
4. **¿El mismo optimizador mejoró?** No de forma estable; a veces no cambiar fue más barato que “corregir” mal.
5. **¿Evó operaciones bien modeladas?** Sí (FP = 0 en adequate). D no.
6. **¿La memoria aportó?** El filtro aportó vs D; el tamaño de memoria no mostró curva económica clara vs C.
7. **¿Colaboración externa?** Beneficio marginal despreciable en esta prueba.
8. **¿Qué se puede afirmar sin campo?** Que una capa de aplicabilidad reduce recomendaciones espurias de memoria; que V1 no era la hipótesis; que el lab ya no filtra futuro.
9. **¿Qué contradice la hipótesis?** E no supera a C en detección ni en −5 % de costo.
10. **¿Merece continuar?** Sí como **investigación/producto de diagnóstico asistido**, no como promesa de optimizador superior. Priorizar: modelos de causa no escalares, prueba humana de tiempo de investigación, datos privados de un operador.

## Contra umbrales del protocolo

| Umbral | Estado |
|---|---|
| −5 % costo vs referencia | No |
| −30 % esfuerzo humano | No medido |
| FP controlados | Sí (E) |
| 0 inadmisibles / 0 fugas | Sí en batería |
| Memoria con beneficio marginal claro | No vs C |

V1 permanece archivada: no usarla para vender ni para enterrar el proyecto.
