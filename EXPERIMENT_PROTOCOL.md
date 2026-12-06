# Protocolo experimental — FlowIQ L17

Fecha de cierre de criterios: **6 de diciembre de 2026**, antes de las comparaciones finales.
Laboratorio: `FlowIQ-investigacion`. No es el producto del hackathon.
Desafío oficial: L17 — sincronizar sets, arena y cuadrillas cuando cambia el programa ([catálogo](https://vacamuertabuild.com.ar/desafios)).

Los umbrales de abajo no se mueven después de ver quién gana.

## Unidad de análisis

Una **excepción de planificación**: cambio de ventana de un set (demora, adelanto o interrupción) que desalineá pedidos de arena. Primer laboratorio: **solo arena**. Agua y cuadrillas quedan fuera hasta que el modelo de arena esté verificado.

## Hipótesis (resumen)

Ver `HYPOTHESIS.md`.

- **H0:** un optimizador convencional competente + búsqueda de experiencias, con la misma información, iguala o supera a FlowIQ.
- **H1:** FlowIQ mejora ≥30 % el esfuerzo de resolución **o** ≥5 % el costo neto, sin deterioro material del otro, con cero planes finales inadmisibles.

## Métodos comparados

Todos reciben las mismas observaciones iniciales, el mismo presupuesto de consultas y las mismas restricciones.

| ID | Método |
|---|---|
| A | Plan original sin reoptimizar |
| B | Reglas operativas (prioridad continuidad del set, buffer mínimo) |
| C | Optimización determinista con horizonte móvil (OR-Tools) |
| D | C + búsqueda estructurada de experiencias (sin filtro de aplicabilidad) |
| E | FlowIQ: recuperación + filtro de aplicabilidad + reevaluación con el mismo solver |

## Escala económica (hipotética, congelada)

No son costos de un operador argentino. Se usan solo para ranking relativo.

| Concepto | Valor | Clasificación |
|---|---:|---|
| Costo de set detenido por falta de arena | 8 000 USD/h | ASSUMPTION (orden de magnitud EE.UU. 5–20k; no local) |
| Costo de espera de camión | 80 USD/h | ASSUMPTION |
| Costo de viaje cargado | 4 USD/km | ASSUMPTION |
| Costo de reprogramación (fijo) | 500 USD | ASSUMPTION |
| Capacidad típica de camión | 30 t | REFERENCE (literatura / Avancargo) |
| Arena por etapa | 232 t | DERIVED (mediana Adjunto IV Vaca Muerta filtrada) |
| Etapas por pozo (mediana) | 40 | DERIVED |
| Consumo de etapas por día productivo | 8 | ASSUMPTION (no se deduce del calendario del Adjunto IV) |

Umbral económico de H1: **5 %** del costo neto de la referencia C en el mismo escenario.
Umbral de esfuerzo: **30 %** menos consultas/pasos hasta decisión admisible, sin subir el costo neto más de **2 %**.

## Semillas y presupuestos

- Semillas de escenario: `20261206 + i` para i = 0…29 (30 escenarios en la pasada rápida).
- Memoria de aprendizaje: 0, 10, 25, 50, 100 (si el cómputo lo permite; no pasar a 200 si no aporta).
- Conjuntos: 70 % genera experiencias; 30 % evalúa. Separados por semilla de escenario.
- Pasada rápida: ≤45 minutos. Intermedia: ≤2 h. Avanzada: solo con autorización.

## Verificación del simulador (obligatoria antes de comparar)

- Conservación de masa de arena.
- Inventario ≥ 0.
- Capacidad de depósito respetada.
- Un camión no está en dos lugares.
- Casos manuales en `tests/`.

## Criterios GO / NO-GO (congelados)

**GO experimental** si, en el conjunto de evaluación:

1. E reduce costo neto ≥5 % vs el mejor de A–D, o reduce esfuerzo ≥30 % sin deterioro de costo >2 %, en mediana pareada.
2. Intervalo de bootstrap 95 % de la diferencia de costo no incluye el cero en sentido contrario a la ventaja, **o** el esfuerzo cumple con claridad.
3. Cero planes finales inadmisibles.
4. Cero fugas en las pruebas de aislamiento definidas.
5. La memoria muestra beneficio marginal medible en al menos un tamaño intermedio vs memoria 0 (no se exige curva siempre ascendente).

**GO CONDICIONAL** si el mecanismo funciona y hay evidencia parcial, pero faltan datos operativos privados o la ventaja no es estable.

**NO-GO** si C o D igualan o superan a E con menos complejidad, o la memoria no aporta, o el sistema aumenta la carga.

## Qué no se afirma

- Que una simulación es validación de campo.
- Que los USD hipotéticos son pérdidas reales de Vaca Muerta.
- Que el Adjunto IV contiene esperas de camiones o DTM.
- Superioridad comercial general sin piloto industrial.
