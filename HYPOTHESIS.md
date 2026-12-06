# FlowIQ L17 — Hipótesis

Fecha: 2026-12-06. Este documento fija qué se pondrá a prueba **antes** de construir o ejecutar nada. Los umbrales salen del documento interno [S63] y deben congelarse en el protocolo experimental antes de correr escenarios. Las fuentes [S#] remiten a `INDUSTRY_RESEARCH.md`.

## 1. Unidad de análisis

Una **excepción de planificación**: un cambio en la ventana de un set de fractura (adelanto, demora, parada o DTM) que deja pedidos de arena, camiones o cuadrillas fuera de su ventana. Se incluyen su resolución y su resultado. No es cada camión ni cada mensaje [S63].

Alcance del primer laboratorio: **arena y ventanas de sets**. Agua y cuadrillas entran solo como restricciones externas, si hay parámetros justificables [S63]. No hay datos públicos desagregados de agua [S26] ni de turnos de cuadrillas.

## 2. Hipótesis principal

**H0 (nula).** Ante excepciones de abastecimiento de arena causadas por cambios del programa de sets, una herramienta convencional competente obtiene resultados **iguales o mejores** que FlowIQ en:

- tiempo total de resolución;
- costo neto;
- servicio (horas de set sin insumo atribuibles a logística).

La herramienta convencional se compone de un optimizador con horizonte móvil, el mismo contexto autorizado y búsqueda textual o estructurada de experiencias pasadas, con la misma evidencia y el mismo presupuesto de consultas. Por lo tanto, FlowIQ no agrega valor suficiente que justifique su complejidad.

**H1 (alternativa).** FlowIQ, con su filtro contextual de aplicabilidad, validación de candidatos y memoria estructurada de decisiones y resultados, logra al menos una de estas dos mejoras frente a esa misma herramienta convencional (grupo C):

- **Vía de esfuerzo:** al menos **30% menos tiempo total de resolución**, sin deterioro material de costo ni servicio.
- **Vía económica:** al menos **5% menos costo neto**, sin deterioro de servicio ni esfuerzo.

En ambas vías tiene que haber **cero planes finales inadmisibles** y **cero fugas** en las pruebas de aislamiento definidas [S63].

La hipótesis nula es la posición por defecto. Varias herramientas existentes cubren partes del problema (ver `COMPETITIVE_MATRIX.csv`):

- **Optimización y simulación de abastecimiento:** nonlinear, con la misma pila OR-Tools + SimPy [S18][S19].
- **Pronóstico y reasignación logística:** Liberty Sentinel, en EE. UU. [S4].
- **Captura de juicio y resultados de decisiones:** Seeq Decision Capital [S7].
- **Visibilidad, alertas y certificación:** Avancargo, VM Connect, RTIC de YPF [S8][S51][S30].

## 3. Sub-hipótesis (cada una se evalúa por separado)

| ID | H0 | Comparación [S63] | Qué aísla |
|---|---|---|---|
| H-INFO | Agregar contexto humano verificado al optimizador no mejora el resultado | A (optimizador con datos actuales) vs B (A + contexto autorizado) | Valor de la información, no de FlowIQ |
| H-MEC | El filtro contextual y la validación de FlowIQ no superan a la búsqueda convencional de experiencias | C vs D | **Valor del mecanismo FlowIQ** (la prueba central) |
| H-MEM | Agregar experiencias (0/10/25/50/100/200) no mejora, o empeora, el desempeño | D con memorias anidadas | Si la memoria ayuda. No se impone una curva ascendente |
| H-SIM | La recuperación por similitud sola rinde igual que el filtro de condiciones duras + similitud | Ablación dentro de D | Si el filtro de aplicabilidad importa |
| H-ESF | FlowIQ no reduce, o aumenta, el aporte manual por caso | D vs C en la prueba humana mínima | Carga humana: objetivo de diseño de mediana < 60 s por caso que requiera intervención; medirlo, no prometerlo |
| H-TRANSF | Una experiencia de la organización A no mejora el desempeño de B evaluado con datos de B | B sin memoria vs B con aporte externo | Colaboración. Es una hipótesis independiente, no requisito del valor inicial |

## 4. Qué se mide

**Métricas primarias** (definidas antes de ejecutar; las calcula un evaluador separado, no el LLM):

| Métrica | Definición operativa | Unidad |
|---|---|---|
| Tiempo total de resolución | En el laboratorio: pasos y consultas hasta una decisión admisible, más tiempo de cómputo (recuperación, inferencia y solver por separado). En la prueba humana: reloj desde la alerta hasta la decisión registrada, **incluyendo correcciones y documentación** | consultas; s |
| Costo neto de la excepción | Costo esperado del plan actual − costo esperado del candidato − costo incremental de implementar. Tarifas marginales; sin duplicar esperas incluidas en tarifa; sin sumar alternativas excluyentes [S63] | USD (hipotético en el laboratorio) |
| Horas de set sin insumo atribuibles a logística | Excluye la parada original que generó la excepción [S63] | h |
| Planes inadmisibles | Violan una restricción dura: malla o lote, capacidad, acceso, HSE, ventana | conteo (meta 0) |

**Métricas secundarias:**

- Horas de espera de flota.
- Horas de espera de cuadrilla, solo si se modela.
- Distancia adicional.
- Cambios del plan.
- Cantidad de preguntas al humano y cuántas eran evitables porque el dato existía en otra fuente.
- Score de desempeño 0–10 y confianza de evidencia, siempre por separado [S63].

**Diseño:**

- **Escenarios:** pareados, con las mismas trayectorias exógenas y semillas para todos los métodos. Propuesta: 100 escenarios × al menos 3 semillas [S63].
- **Reporte:** media, mediana, percentiles, peor caso y diferencias pareadas con intervalos.
- **Réplicas correlacionadas:** no se tratan como independientes.
- **Resultados negativos:** se publican.
- **Conjuntos separados:** ajuste y prueba se separan por familia de configuración y por tiempo. No se cargan resultados futuros en la memoria [S63].
- **Tolerancias de no inferioridad** de costo y servicio: **no están definidas todavía**. Deben fijarse y congelarse antes de la primera corrida.

**Parámetros con evidencia pública** (para calibrar escala, no como verdad):

- Unas 240 t de arena por etapa [S18][S20].
- Unos 30 t por camión [S18].
- Viaje Entre Ríos–Neuquén de 48 h esperado frente a 70–75 h informado. Es una sola fuente replicada en varios medios [S14].
- Stock de 2–3 días [S14] o buffer de 3–4 etapas [S28].
- Distribución de etapas, arena y agua por pozo: Adjunto IV [S58].

**Parámetros sin evidencia local, que quedan como supuestos explícitos con análisis de sensibilidad:**

- Costo por hora de set, flota y cuadrilla. Solo hay valores de EE. UU. publicados por proveedores [S32][S33][S34][S35].
- Frecuencia y anticipación de los cambios de programa.
- Distribución de la duración de la espera.

## 5. Criterios de decisión

- **GO de laboratorio:** se cumple H1 por la vía de esfuerzo o la económica, la memoria aporta un beneficio marginal (H-MEM) y no hay planes inadmisibles ni fugas.
- **GO condicional:** solo se acredita el mecanismo en simulación. **No equivale a validación industrial** [S63].
- **NO-GO:** cualquiera de estas condiciones:
  - C obtiene lo mismo con menor complejidad.
  - La memoria no ayuda o perjudica.
  - Se agrega carga humana sin beneficio.
  - El resultado depende de supuestos favorables que no sobreviven al análisis de sensibilidad.
- **Límite matemático aceptado:** si el optimizador conoce todas las restricciones y resuelve el mismo objetivo de forma óptima, FlowIQ no puede mejorarlo en ese problema [S63]. Cualquier ventaja debe venir de tiempo, incertidumbre, selección de consultas o transferencia de experiencia. Si los escenarios no tienen incertidumbre ni información faltante, **H0 se cumple por construcción**, y eso hay que reportarlo.

## 6. Qué NO se afirma

- **No** se afirma que FlowIQ sea superior a ningún producto existente. No hubo comparación directa con Sentinel, PropConnect, Avancargo, Seeq, Cognite, Celonis ni nonlinear. Lo que se conoce de ellos es documentación pública, en su mayoría del propio proveedor.
- **No** se afirma que la idea sea nueva. Capturar juicio experto, razonamiento de decisiones y resultados como activo reutilizable es la propuesta explícita de Seeq [S7]. Si FlowIQ tiene alguna diferencia, sería de **aplicación**: excepciones de abastecimiento de fractura en Vaca Muerta, con contrafactual simulado. No es una diferencia de concepto. Que no se haya encontrado documentación pública de esa aplicación no prueba que no exista; puede estar en herramientas internas como el RTIC de YPF [S30].
- **No** se afirma que las 1.029 etapas "caídas" de junio de 2026 se deban a la logística. Las dos notas que las reportan se contradicen sobre la causa [S11][S12].
- **No** se afirma ningún ahorro en dólares para una operadora ni para la cuenca. Los costos del laboratorio son hipotéticos [S63]. No se encontraron costos públicos de espera en Argentina.
- **No** se afirma que un resultado simulado anticipe adopción, aceptación por ingenieros ni ahorro de campo. Una curva de aprendizaje simulada no demuestra adopción humana [S63].
- **No** se afirma que las políticas computacionales usadas para generar experiencias representen a personas reales [S63].
- **No** se afirma acceso a datos privados, a APIs de terceros ni a integraciones probadas. Las APIs simuladas no equivalen a integraciones comerciales [S63].
- **No** se afirma que el score 0–10 sea una pérdida porcentual ni una evaluación de personas [S63].
- **No** se afirma que agua y cuadrillas estén resueltas en el primer laboratorio.
- **No** se afirma legalidad de un esquema de colaboración entre operadoras. Requiere revisión jurídica (Ley 27.442 y otras) [S63].

## 7. Hipótesis de problema (no se prueba con el simulador)

Existe un dolor recurrente que las herramientas ya instaladas no resuelven: excepciones por cambio de programa de sets cuya resolución es lenta, costosa o no deja aprendizaje reutilizable.

- **Evidencia pública a favor (débil):**
  - L17 fue propuesto por un inscripto [S1].
  - La prensa reconoce problemas de coordinación [S11][S12][S20].
  - Hay márgenes de stock bajos [S14].
- **Evidencia en contra o competidora:**
  - Varios proveedores y la principal operadora ya invierten en visibilidad, control y optimización [S8][S18][S29][S30].
  - Un caso local publicado logró mejoras con GPS, dashboards y protocolos, sin una capa de aprendizaje [S28].
- **Cómo se valida:** con entrevistas de la etapa 0 (completación, logística, despacho, almacén, Finanzas, IT/OT) y con una muestra histórica autorizada [S63].
- **Si las entrevistas muestran que el cliente ya resuelve esto con su plataforma: integrar o no vender** [S63].
