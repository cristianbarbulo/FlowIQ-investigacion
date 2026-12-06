# FlowIQ L17 — Investigación de industria: sincronización de sets, arena y cuadrillas en Vaca Muerta

Fecha de consulta de todas las fuentes: **2026-12-06**. Las fuentes están numeradas [S#] al final, con URL y tipo.

## 0. Cómo leer este documento

- **Tipo de fuente.** Cada dato lleva su fuente y su tipo: oficial, paper técnico, prensa, proveedor (autodeclarado) o red social. Un dato de proveedor describe lo que el proveedor afirma, no un resultado auditado.
- **Prensa.** Las notas sectoriales de junio–noviembre de 2026 se usan como contexto y orden de magnitud, no como auditoría causal.
- **Lectura completa o extracto.** Algunas fuentes se leyeron completas (WebFetch) y otras solo a partir del extracto que devolvió el buscador (WebSearch). Estas últimas se marcan como *(extracto)*. No se leyeron textos completos de papers pagos: solo los resúmenes.
- **Datos de Argentina frente a datos de EE. UU.** Cuando un número proviene de EE. UU. (Permian u otra cuenca), se indica. No es transferible sin validación.
- **Ausencia de datos.** "No se encontró" significa que no apareció en las fuentes consultadas. No significa que no exista.

---

## 1. Qué pide L17 (fuente oficial del evento)

Según el catálogo oficial de Vaca Muerta Build [S1]:

> **L17 · Fractura y abastecimiento — Cómo sincronizar sets, arena y cuadrillas.** "Cuando cambia el programa de un set, los camiones y las cuadrillas pueden llegar antes o después de la ventana de trabajo." Origen: aporte de la inscripción.

**Observaciones:**

- **Ficha breve.** L17 es uno de los "otros 20 temas" de Logística, no una de las fichas desarrolladas. No trae "Quién interviene" ni "Información por verificar".
- **Fichas con solapamiento fuerte, que sí están desarrolladas:**
  - **L07 · Abastecimiento de arena por etapa.** Interviene coordinación de arena, transporte y programa de completación. El stock total puede ocultar un faltante del tipo de arena que pide la etapa.
  - **L02 · Reprogramación de entregas ante demoras.** Interviene despacho de flota y recepción. "Al reasignar un vehículo se puede recuperar una ventana y perder otra."
  - **L03 · Vigencia de la información de despacho.** Interviene el despachante y el referente de la locación. Un aviso vencido "puede movilizar un camión que no podrá descargar".
  - **L01 · Agua de fractura.** Interviene coordinación de agua y supervisión de completación.
- **Regla del evento:** cada equipo trabaja sobre **un solo desafío**. Hay tres mesas de jurado (Energía, Logística, HSE), 2 minutos de demo y 2 de preguntas, y "Solución y demo" es el criterio que más pesa [S1].
- **Antecedente en las inscripciones:** entre las propuestas de Logística figura "Anticipar faltantes de arena de fractura combinando inventario, consumo y llegada prevista de camiones" [S1]. Es probable que otros equipos ataquen un problema contiguo.

---

## 2. Qué es un set de fractura

- **Definición.** El IAPG lo llama "set de fractura (frac spread)": el conjunto de equipos que ejecuta la estimulación [S21].
  - **Componentes que lista el IAPG:** bombas de fractura, frac manifold, blender, unidad de hidratación, zipper, cabina de control (data van), unidad de químicos, sand conveyor y recarga de combustible. La arena llega en sand box o silo [S21].
  - **Parámetros por set en su modelo:** 26 bombas, unas 52.000 HHP instaladas, 10 frac tanks, 3 tanques australianos y 120 sand boxes [S21]. Son valores promedio de un modelo de cadena de valor, no un censo.
- **Secuencia de la terminación (IAPG) [S21]:**
  - **Pre-frac:** limpieza, apertura de camisa, lubricadores, DFIT, movilización del frac spread, conexión de manifold.
  - **Frac:** bombeo por etapas, transporte de proppant, control desde el data van, técnica zipper o dual.
  - **Post-frac:** flowback y limpieza con coiled tubing.
- **Data van.** Registra presión, caudal, volumen y concentración. En algunos casos esos datos se transmiten en tiempo real a oficinas [S21][S62].
- **Modalidades.**
  - **Zipper:** se alternan pozos de un pad sin desmontar equipos [S21].
  - **Simul-frac / dual frac:** se estimulan dos pozos en paralelo con una sola flota, lo que "duplica la velocidad de ejecución de las etapas por día" según prensa [S61]. Esto sube la demanda instantánea de arena y agua.
- **Ritmo, según cada fuente (las definiciones difieren):**

  | Fuente | Dato | Naturaleza del dato |
  |---|---|---|
  | IAPG [S21] | 9 fracturas/día por set; 5,6 días de fractura por pozo; 22 días de set por pad | Supuestos del modelo |
  | nonlinear [S19] | 8,5 etapas/día en zipper | Parámetro de escenario |
  | YPF [S29] | 259 etapas/mes por set en el 2.º trimestre de 2025 | Dato propio de la operadora |
  | vacamuerta.ar [S20] | 5,2 etapas/día por equipo en la cuenca | Prensa; probablemente promedio calendario que incluye días sin asignación (no está aclarado) |
  | LM Neuquén [S22] | Récords de 14 etapas en 24 h y de 21,9 a 22,5 h de bombeo efectivo | Prensa |

  **Conclusión:** "etapas/día" no es comparable sin conocer el denominador (día calendario, día operativo o día de set asignado).
- **Mercado de sets.**
  - **Junio de 2026:** Halliburton hizo cerca del 52% de las etapas, SLB el 26%, Calfrac el 9%, Tenaris el 7% y SPI el 6% [S11][S12].
  - **Disponibilidad:** 14 sets disponibles y 10 activos en junio [S11]. 15 sets con 4 ociosos en septiembre [S25].
  - **Operadoras:** YPF concentra cerca del 58% de las etapas identificadas para 2027 [S20].

## 3. Cómo se programa una campaña de fractura

**Evidencia pública directa sobre el proceso interno de una operadora: escasa.** Lo que sí está documentado:

1. **Cronograma anual de pads.**
   - **Qué asigna y secuencia:** pads ya perforados, a rigs y sets, con precedencias fijas: armado de rig → perforación → desarmado → armado de set → fractura → desarmado de set.
   - **Cola de fractura:** los pads perforados pasan a "en espera de set de fractura" [S19].
   - **Objetivo típico:** producción o barriles en el año. El paper de nonlinear lo modela con programación por restricciones (OR-Tools) y prueba su robustez con simulación de eventos discretos (SimPy) [S19].
   - **Resultado de esa simulación:** la probabilidad de cumplir el plan varía mucho según la función objetivo (0,92, 0,09 y 0,247 en tres escenarios). La probabilidad de stand-by de sets ronda 0,17–0,21 [S19]. Son escenarios sintéticos calibrados con datos históricos que el paper no publica; no son una medición de campo.
2. **Brecha entre niveles de decisión.** El mismo paper señala una "escisión conceptual entre las distintas jerarquías de decisión": la incertidumbre se considera al dimensionar recursos pero "se deja de lado a la hora de realizar el programa" [S19]. Es una afirmación de un consultor, no un estudio de campo. Es relevante para L17 porque describe exactamente la desalineación entre plan y ejecución.
3. **Del cronograma a la logística.** Con el cronograma de fractura como dato (qué pad y cuándo), se planifica el abastecimiento de arena a mediano plazo (meses): orígenes, destinos, tipo de malla, modo de transporte y stock en hubs [S18].
4. **Ejecución diaria.** El "planning diario" de servicios lo controlan torres de control o 4PL que contrastan lo ejecutado contra lo programado [S8]. Hay centros de operación en tiempo real de la operadora: el RTIC de YPF centraliza "las 14 operaciones" de perforación y fractura, y otro RTIC en Neuquén cubre producción, mantenimiento, servicio de pozo y logística [S29][S30].
5. **Cambio de modalidad.** Ver sección 6.

**No se encontró documentación pública** sobre el formato, la frecuencia de revisión ni el sistema en que las operadoras de Vaca Muerta publican y versionan el programa de sets. Hay que relevarlo en entrevistas (etapa 0 del PDF interno [S63]).

## 4. Abastecimiento de arena

**Volumen.**

- **Por etapa:** unas **240 t** [S18][S20]. Contraste: en junio de 2026, "más de 600.000 t" para 2.760 etapas equivale a unas 217 t/etapa [S11]. Es consistente en orden de magnitud.
- **Por pozo y pad:** un pozo tipo de 50 etapas lleva unas 12.000 t; un pad de 3–6 pozos, entre 36.000 y 72.000 t [S18].
- **Camiones:** más de 100 por día por pad, a unos 30 t cada uno [S18]. El IAPG usa 580 viajes de camión de arena por pozo [S21].
- **Demanda anual:** las proyecciones no coinciden entre sí.

  | Fuente | Proyección |
  |---|---|
  | ADNSUR [S14] | 5,5 Mt en 2025 → unos 8 Mt en 2026–2027 |
  | Planeta Camión [S16] | 7 Mt en 2026 |
  | nonlinear [S18] y Bloomberg Línea [S56] | Unos 6 Mt en 2026 |
  | vacamuerta.ar [S20] | 9,4 Mt en 2027 con 39.000 etapas |

  Las cifras de etapas también difieren: 28.000 para 2026 según [S20] y [S26]; 32.570 según [S11]; unas 30.000 según [S16]. **Usar rangos, no un valor único.**

**Origen y calidad.**

- **Participación:** cerca del 75% llega de Entre Ríos (y norte bonaerense según [S56]) y cerca del 25% de fuentes cercanas [S14][S15][S16].
- **Tres "tiers", según prensa [S14]:**
  - **Tier 1:** Ibicuy, cantera, 99% de sílice.
  - **Tier 2:** arena de río del Paraná (Zárate/Campana), 94% de sílice.
  - **Tier 3:** cercanía en Río Negro, más gruesa y barata de transportar.
- **Río Negro:** produjo 1,5 Mt en 2025, con una caída anual del 42,6% [S56].
- **Implicancia para L17:** **el tipo de arena (malla y calidad) es una restricción dura.** El catálogo lo dice explícitamente: el stock total puede ocultar un faltante del tipo requerido [S1, L07].

**Transporte.**

- **Flota:** entre 4.000 y 4.300 camiones, con un promedio de 6 viajes por mes [S14][S15][S16][S17].
- **Duración del viaje:** el tramo Entre Ríos–Neuquén "debería" tardar 48 h y hoy tarda entre 70 y 75 h.
  - **Causas mencionadas:** canteras, centros de carga y descarga, clima, rutas y requisitos distintos de cada operadora sobre tipo de camión y procedimientos (Francisco Firpo, SIXCO, citado en [S14][S17]).
  - ⚠️ **Advertencia:** las cinco notas que lo publican [S14][S15][S16][S17][S59] reproducen **el mismo informe**. No son corroboraciones independientes.
  - ⚠️ **URL caída:** la nota de Vaca Muerta Digital citada en el PDF interno [S13] devolvió **404** el 2026-12-06.
- **Retorno vacío:** la prensa menciona viajes de regreso sin carga [S16]. Un proveedor afirma que el 80% vuelve vacío y que el costo lo absorbe el transportista [S52]. Es una afirmación de LinkedIn sin metodología.
- **Tren:** la capacidad ferroviaria actual hacia la zona es "menor a 100.000 t/año" según Bloomberg Línea [S56]. El Gobierno nacional habla de 700.000 t/año de carga ferroviaria total a Vaca Muerta (todos los productos), con un objetivo de 4,1 Mt en 2030 [S57]. Miden alcances distintos. Para el horizonte del hackathon, **la arena se mueve casi toda en camión**.

**Última milla y almacenamiento en locación.**

- **Formatos:** big bags (obsoletos), luego sand boxes o contenedores y ahora silos móviles. Por ejemplo, NRG opera sets SandBank de 6 silos, de unas 1.000 t en total, con descarga de hasta 4 camiones tolva simultáneos [S60]. También hay contenedores Lumas Box (AESA) [S60].
- **Margen de stock:**
  - "Apenas dos o tres días de arena en stock" (debate de EconoJournal, citado por ADNSUR [S14]).
  - "El set de fractura no puede parar ni una hora" (Guillermo Murphy, VP Supply Chain de Tecpetrol [S14]).
  - Un caso presentado en SPE 2026 mantuvo **buffers de 3 o 4 etapas** con monitoreo predictivo de stock [S28].
- **Decisiones de diseño que plantea un consultor local [S18]:**
  - Envío directo desde cantera o a través de un hub.
  - Cuánto stock por pad: si es excesivo, se forman colas de camiones; si es escaso, el set se queda sin arena.
  - Cómo repartir entre orígenes con límite diario.
  - Hubs de contingencia y camiones "on-call" o "bomberos".
  - Flota variable frente a flota fija más stock.
  - Qué hacer durante el DTM (desmontaje, transporte y montaje) del set: acumular, vender el excedente a otra operadora o reducir flota.

## 5. Agua y cuadrillas

**Agua.**

- **Consumo:** referencia de 1.250 m³ por etapa (rango 1.000–1.500); 30.000–45.000 m³ por pozo [S26]. Un documento técnico de 2018 usaba 1.500 m³ por etapa y 6.000 m³ por día por set [S27].
- **Datos públicos:** "En Argentina no existe un registro público, oficial y desagregado del agua efectivamente captada por cada operación de fractura" [S26]. Las cifras agregadas son órdenes de magnitud.
- **Logística:** el transporte pesa cerca del 43% del costo del agua (referencias internacionales usadas por el autor) y "un pozo puede requerir del orden de 600 viajes de camión asociados al agua" [S26].
- **Última milla:** acueducto o captación → piletas → mangueras, tanques australianos o camiones cisterna [S27].
- **Para L17:** el agua es otra restricción de ventana (L01 del catálogo). El PDF interno decide representarla como restricción externa en el primer laboratorio [S63]. Es razonable porque no hay datos públicos para modelarla.

**Cuadrillas.** En L17, "cuadrillas" no es un término único; en las fuentes aparecen:

- **Personal del set:** unas 20–30 personas por turno según un medio regional [S23-bis].
- **Líneas de servicio asociadas:** wireline o plug & perf, coiled tubing y flowback.
  - Una cuadrilla de wireline típica son 4–5 personas lideradas por un field engineer, que coordina con el cliente, con fractura y con otras líneas [S64] (perfil individual, baja autoridad).
  - El supervisor de coiled tubing o wireline "acuerda cada bajada con el Company Man", con régimen 14×7 o 14×14 [S24] (fuente de reclutamiento, baja autoridad).
- **Cuadrillas de montaje y tendido de líneas:** el IAPG estima 11 personas para puesta en marcha [S21].
- **Choferes de camiones** de arena y agua.

Evidencia cualitativa de tensión: con el bombeo continuo, "mayor velocidad + mismo personal = más errores, más desgaste y más riesgo" (nota de opinión [S23]).

**No se encontraron datos públicos** sobre: ventanas de turno por cuadrilla, costo de espera de cuadrilla en Vaca Muerta, ni cómo se notifica a cada línea de servicio un cambio del programa del set. **Restricción de diseño:** el PDF interno exige minimizar datos personales y no controlar personal [S63].

## 6. Qué pasa cuando cambia el programa

**Mecanismos documentados (fuentes mixtas):**

| Evento | Consecuencia documentada | Fuente |
|---|---|---|
| Parada no planificada del set | Se pausa la necesidad de entregas entrantes; logística decide si redirige cargas a otras locaciones; al reanudar, se retoma el pedido y el ruteo | Liberty, flujo de Sentinel (proveedor, EE. UU.) [S4] |
| Parada del set con silos llenos | Los camiones no pueden descargar y cobran detención hasta que se reanuda; esperas de 8–12 h "no son raras" con camiones neumáticos | Hart Energy (EE. UU.; artículo que promociona un sistema de cajas) [S34] |
| Aceleración del ritmo de un pad | Hay que reforzar la ruta; se definen camiones on-call para evitar quiebre de stock | nonlinear (consultor AR) [S18] |
| DTM del set (baja puntual de demanda) | Acumular stock, vender excedente a otra operadora o reducir flota | nonlinear [S18] |
| Demora de camión | Reasignar recupera una ventana y puede perder otra | Catálogo L02 [S1] |
| Aviso vencido (acceso o recepción) | Se despacha un camión que no podrá descargar | Catálogo L03 [S1] |
| Bloqueos de ruta, conflictos gremiales, clima | Riesgo de NPT; protocolo de reemplazo de camión si la reparación supera 20–30 min | Paper SPE Argentina 2026 (resumen) [S28] |

**Lo que no se sabe públicamente:**

- Con cuánta anticipación se comunica un cambio de ventana.
- Cuántos cambios hay por semana.
- Qué proporción termina en espera del set, de los camiones o de las cuadrillas.

**Etapas "caídas" en junio de 2026: evidencia contradictoria.** Ambas notas derivan de un informe de Tecnopatagonia que no se pudo consultar directamente.

- **vacamuerta.ar [S11]:** 1.029 etapas "caídas o perdidas", equivalentes a unos 12 días de actividad. "No se trata de una limitación logística ni de falta de equipos sino de etapas que directamente nunca fueron asignadas". En el mismo artículo habla después de "restricciones logísticas o de abastecimiento de materiales, el mismo cuello de botella que ya dejó su marca en junio".
- **Neuquén Con Vos [S12]:** las mismas 1.029 etapas "no se concretaron por demoras logísticas"; "el problema no fue la falta de equipos sino demoras en la organización de tareas, abastecimiento y coordinación". Titula que las etapas "retrocedieron", aunque junio fue récord en las dos notas.

**Conclusión:** no se puede atribuir esas 1.029 etapas a la logística de arena ni usarlas para dimensionar el valor de FlowIQ. A lo sumo sirven como indicio de que la coordinación entre operadoras y prestadoras es un tema reconocido públicamente.

## 7. Sistemas en uso (documentados públicamente)

Detalle en `COMPETITIVE_MATRIX.csv`. Resumen por capa:

- **Planificación de cronograma y abastecimiento:**
  - Optimización más simulación ofrecida por consultoras locales (nonlinear [S18][S19]).
  - Herramientas internas de operadoras: no documentadas públicamente, salvo los RTIC de YPF [S29][S30].
- **TMS, torre de control y FSM:**
  - Avancargo: TMS, Task Manager FSM y Control Tower 4PL, con cliente declarado Vista y otros [S8][S9][S10][S55].
  - VM Connect: orientado a transportistas [S51].
  - HYDRA: plataforma interna del transportista Peduzzi [S53].
  - Andes Tracer: software de última milla poco documentado [S54].
- **Logística integrada de la empresa de fractura:**
  - Liberty Sentinel y PropX PropConnect en EE. UU. [S2][S4][S36].
  - Halliburton: software integrado y rastreo de contenedores [S49].
  - **No se encontró evidencia pública** de que Sentinel o PropConnect operen en Argentina. Liberty no figura entre las empresas de fractura listadas por la prensa para junio de 2026 [S11]. Eso no prueba ausencia.
- **Video y telemetría en locación:** Altave HARPIA reconstruye la circulación de camiones en la locación (esperas, descargas, filas) [S31].
- **ERP o TM corporativo:** SAP S/4HANA expone la API `API_FREIGHTORDER` (OData V4) en la versión Cloud [S40]. **Qué ERP y TM usa cada operadora: no verificado.**
- **Analítica industrial y decisiones:**
  - Seeq: Decision Capital [S7].
  - Cognite: Data Fusion y Atlas AI, con casos en datos de pozo (WellView) [S42][S43][S44].
  - Process mining: Celonis OCDM y herramientas OCEL [S46][S48].
  - **Uso documentado de estas tres en logística de arena o fractura de Vaca Muerta: no se encontró.**
- **Status quo:** proveedores y medios describen que la coordinación y la certificación dependían de "planillas o mensajes", llamadas y WhatsApp [S8][S9][S53]. Es un relato interesado (lo usan para vender su reemplazo), pero consistente entre fuentes.

## 8. Costos de espera

⚠️ **No se encontró ninguna fuente pública con costos de espera de un set de fractura en Argentina.** Todo lo siguiente es de **EE. UU.**, en su mayoría de **proveedores con interés comercial**, y de años distintos:

| Concepto | Valor | Fuente y sesgo |
|---|---|---|
| Downtime del completion spread | USD 5.000–6.250/h (USD 120.000–150.000/día) | Presentación a inversores de Solaris, 2020 [S32]; vende sistemas para evitarlo; excluye la demora de camiones |
| Una hora esperando arena | "upwards of USD 20,000" | AOGR [S33]; artículo sobre una solución de contenedores |
| Standby del set | "> USD 100,000 per day" | Hart Energy [S34]; promociona un sistema de cajas |
| Detención de camión en locación | ~USD 3/t por hora (~2% del costo entregado por tonelada) | Hart Energy [S34] |
| NPT esperando arena | USD 5.500/h (pozos chicos) a USD 10.000+/h; espera de transportista ~USD 2.000/h | LogistixIQ [S35]; marketing de proveedor |

**Mecanismos de costo documentados en Argentina, sin valores:**

- Contratos de servicios "por performance" que pagan por kilómetro recorrido, kilómetro parado y ralentí, en lugar de jornada [S8]. Implica que **en algunos contratos la espera se factura explícitamente y en otros queda incluida en la tarifa diaria.**
- "Estadías" en pozo cobradas por transportistas y certificadas con geocerca [S51].

**Implicancia:** los costos del PDF interno (USD 1.800/h por set, 70/h por flota, 100/h por cuadrilla) están rotulados como **hipotéticos** [S63]. Así deben quedar. Los valores de EE. UU. sirven para un análisis de sensibilidad, no como parámetro.

## 9. Indicadores en uso o propuestos

| Indicador | Dónde aparece |
|---|---|
| Etapas por día (cuenca, por set) | [S11][S20][S21][S29] |
| Horas efectivas de bombeo por día; eficiencia (%) | [S22][S23] |
| Ocupación de sets (% del tiempo disponible); sets ociosos | [S11][S25] |
| Etapas "disponibles no realizadas" o "caídas" | [S11][S12]; definición ambigua |
| NPT del set; downtime de entrega de proppant | [S6][S28][S32] |
| Tiempo de ciclo del camión; tiempo ocioso; viajes por camión por mes | [S14][S28] |
| Días de stock en locación; buffer en etapas | [S14][S28] |
| Choferes por trabajo; cargas por chofer por día; tiempo por carga entregada | Liberty, autodeclarado [S2][S6] |
| % de tareas completadas frente a planificadas; cumplimiento de ventanas y SLA; tiempos improductivos y esperas | Avancargo FSM [S9] |
| % de rodaje cargado; estadías certificadas | VM Connect [S51][S52] |
| Días entre fractura y primera producción | Propuesto como "indicador a seguir" [S20] |
| Probabilidad de stand-by del set; probabilidad de cumplir el plan | nonlinear, simulación [S19] |

## 10. Decisiones humanas identificadas

| Decisión | Quién (según fuentes) | Fuente |
|---|---|---|
| Asignación y secuencia de pads a sets | Planificación de la operadora (rol exacto no documentado) | [S19] |
| Cuándo pedir o adelantar arena del tipo requerido | Coordinación de arena, transporte y programa de completación | [S1, L07] |
| Despachar, demorar o redirigir un camión; cuántos camiones on-call | Despachador / central de despacho | [S1, L02][S18][S4] |
| Confirmar acceso, destino y turno de descarga antes de despachar | Despachante + referente de la locación; "la liberación sigue a cargo del responsable" | [S1, L03] |
| Cada bajada de wireline o coiled tubing | Supervisor de la línea con el Company Man | [S24] |
| Decisiones operativas del pozo desde el centro remoto | Jefe de operaciones (RTIC); alertas al Company Man | [S30] |
| Reemplazar un camión averiado | Protocolo: si la reparación supera 20–30 min | [S28] |
| Qué hacer con la arena durante el DTM | No especificado | [S18] |

**Para FlowIQ:** las decisiones ya tienen dueños y en varios casos protocolos. FlowIQ no debe tomar estas decisiones. A lo sumo puede reconstruir el contexto en que se tomaron y su resultado. Ver `HYPOTHESIS.md`.

## 11. Implicancias para FlowIQ L17

1. **Visibilidad y rastreo ya están cubiertos** por varios actores locales (Avancargo, VM Connect, HYDRA, RTIC de YPF, Altave) y extranjeros (Sentinel, PropConnect, Halliburton). Construir "otro tablero de camiones" no aporta; el PDF interno ya lo descarta [S63].
2. **Optimización y simulación del abastecimiento ya se ofrecen localmente** (nonlinear [S18][S19]), con la misma pila técnica que propone el PDF interno para su comparador: OR-Tools más SimPy. Ese comparador A del protocolo **es un servicio que ya existe en el mercado**, no un hombre de paja.
3. **La captura de juicio experto y razonamiento de decisiones como subproducto del trabajo** es exactamente la propuesta de Seeq Decision Capital [S7]. Cognite ofrece agentes que citan los datos sobre un grafo industrial [S43]. **La tesis central de FlowIQ no es conceptualmente nueva.** Lo que no se encontró documentado públicamente es su aplicación a excepciones de abastecimiento de fractura en Argentina. Eso es silencio documental, no una ventaja probada.
4. **Datos públicos insuficientes para atribuir pérdidas.** Adjunto IV da etapas, arena, agua y fechas por pozo [S58], pero no planes, revisiones, viajes, esperas ni costos.
5. **El problema reconocido públicamente es de coordinación entre muchos actores** (operadoras, empresas de fractura, areneras, transportistas). La cooperación entre operadoras, como vender sobrestock [S19], tiene límites legales (Ley 27.442; ver PDF interno [S63]).

---

## Fuentes

Todas consultadas el **2026-12-06**. "(extracto)" indica que se leyó solo el fragmento devuelto por el buscador.

| # | Fuente | Tipo | URL |
|---|---|---|---|
| S1 | Vaca Muerta Build — Desafíos (L17, L01, L02, L03, L07; reglas y jurado) | Oficial del evento | https://vacamuertabuild.com.ar/desafios |
| S2 | Liberty Energy — Sand and Logistics | Proveedor | https://libertyenergy.com/completion-services/sand-and-logistics/ |
| S3 | Liberty Energy — Streamlining Proppant Logistics with Sentinel (página con resumen y enlace) | Proveedor | https://libertyenergy.com/resource-library/streamlining-proppant-logistics-with-sentinel/ |
| S4 | Liberty Energy — Sentinel one-pager (PDF, 2024) (extracto) | Proveedor | https://libertyenergy.com/wp-content/uploads/2024/02/Sentinel-one-pager.pdf |
| S5 | Liberty Energy — Production and Engineering (Sentinel) (extracto) | Proveedor | https://libertyenergy.com/technology/production/ |
| S6 | Wagner, Poppel, McKee — "Getting Granular with Proppant Logistics", SPE-217831-MS, HFTC 2024 (solo resumen). Liberty habla de un "URTeC paper"; no se confirmó que sea el mismo trabajo | Paper (autores de Liberty) | https://doi.org/10.2118/217831-ms |
| S7 | Seeq — "Decision Capital: The Compounding Advantage Behind Industrial AI", 18 sep 2026 | Proveedor | https://www.seeq.com/resources/blog/decision-capital-the-compounding-advantage-behind-industrial-ai/ |
| S8 | EconoJournal — "Cómo las empresas de Oil & Gas coordinan los servicios de campo en Vaca Muerta con un modelo 4PL", 4 dic 2026 (basada en declaraciones de Avancargo) | Prensa | https://econojournal.com.ar/actualidad-mineria-energia/como-las-empresas-de-oil-gas-coordinan-los-servicios-de-campo-en-vaca-muerta-con-un-modelo-4pl/ |
| S9 | Avancargo — Task Manager FSM | Proveedor | https://avancargo.com/servicios-saas-fsm/ |
| S10 | Avancargo — TMS SaaS | Proveedor | https://avancargo.com/servicios-saas/index.html |
| S11 | Vacamuerta.ar — "Vaca Muerta acelera pero choca con su propia logística", 14 jul 2026 | Prensa | https://vacamuerta.ar/vaca-muerta-acelera-pero-choca-con-su-propia-logistica/ |
| S12 | Neuquén Con Vos — "Vaca Muerta: las etapas de fractura retrocedieron durante junio", 12 jul 2026 | Prensa | https://neuquenconvos.com/2026/07/12/vaca-muerta-etapas-fractura-retrocedieron-junio/ |
| S13 | Vaca Muerta Digital — nota citada en el PDF interno. **HTTP 404 el 2026-12-06** | Prensa (no disponible) | https://www.vacamuertadigital.com/noticias/vaca-muerta-el-nino-logistica-arena-fractura |
| S14 | ADNSUR — "Ruta, tren e hidrovía… 8 millones de toneladas de arena", 1 ago 2026 (extracto) | Prensa | https://www.adnsur.com.ar/pulso-energetico/ruta--tren-e-hidrovia--viabilidad-y-posibilidades-para-mover-los-8-millones-de-toneladas-de-arena-que-necesita-vaca-muerta_a6a6e012a1caa263bd6c66582 |
| S15 | Diario Río Negro — "Más de 4000 camiones transportan arenas por mes" (extracto) | Prensa | https://www.rionegro.com.ar/energia/la-enorme-operacion-logistica-detras-de-vaca-muerta-mas-de-4000-camiones-transportan-arenas-por-mes-4692141/ |
| S16 | Planeta Camión — "Hasta 4.300 camiones…", 6 ago 2026 (extracto) | Prensa | https://www.planetacamion.com.ar/hasta-4-300-camiones-sostienen-cada-mes-la-logistica-de-arena-hacia-vaca-muerta/ |
| S17 | La Arena — "4 mil camiones promedian seis viajes al mes" (extracto) | Prensa | https://www.laarena.com.ar/la-pampa/vaca-muerta-4-mil-camiones-promedian-seis-viajes-al-mes-202685080 |
| S18 | nonlinear — "Planificación del abastecimiento de arena en pozos no convencionales", 17 sep 2026 | Consultora (comercial) | https://nonlinear.com.ar/planificacion-del-abastecimiento-de-arena-en-pozos-no-convencionales/ |
| S19 | Espinaco, Montagna, Stablum (nonlinear) — "Optimización y evaluación de factibilidad de cronogramas de operaciones no convencionales", CONEXPLO 2026 | Paper de congreso (autores comerciales) | https://nonlinear.com.ar/wp-content/uploads/2026/10/Conexplo_Sch.pdf |
| S20 | Vacamuerta.ar — "Escenario 2027: la sincronía es la clave…", 2 nov 2026 | Prensa | https://vacamuerta.ar/escenario-2027-la-sincronia-es-la-clave-para-que-vaca-muerta-pase-de-nivel/ |
| S21 | IAPG — "Cadena de valor para el desarrollo de Vaca Muerta: análisis y proyección de insumos y servicios", sep 2025 | Asociación técnica (modelo con promedios) | https://download.iapg.org.ar/IAPG_-_Cadena_de_valor_para_el_desarrollo_de_Vaca_Muerta_-_Analis_y_proyecci%C3%B3n_de_requerimientos.pdf |
| S22 | LM Neuquén (+e) — "Vaca Muerta apunta a las 24 horas de bombeo continuo" (extracto) | Prensa | https://mase.lmneuquen.com/vaca-muerta/vaca-muerta-apunta-las-24-horas-bombeo-continuo-n1251778 |
| S23 | Vacamuertaonline — "Vaca Muerta empuja la eficiencia al límite operativo", 19 ene 2026 (extracto; nota de opinión) | Prensa | https://vacamuertaonline.com.ar/articulo/vaca-muerta-empuja-la-eficiencia-al-limite-operativo.php |
| S23-bis | Vacamuertaonline — "Recursos para Vaca Muerta en el fracking" (extracto; 20–30 personas por turno) | Prensa | https://vacamuertaonline.com.ar/articulo/recursos-para-vaca-muerta-en-el-fracking.php |
| S24 | Selecta One — Supervisor de coiled tubing y wireline (extracto) | Reclutamiento (baja autoridad) | https://selecta.one/argentina/roles/operaciones-de-campo/supervisor-de-coiled-tubing-y-wireline/ |
| S25 | ADNSUR — "Gas, electricidad y datos para el fracking…", 2026 (extracto) | Prensa | https://www.adnsur.com.ar/pulso-energetico/gas--electricidad-y-datos-para-el-fracking--slb--calfrac--tenaris-y-halliburton-innovan-para-acortar-la-distancia-de-vaca-muerta-con-permian_a6adf41baa6427ef3bfcde638 |
| S26 | Ámbito — "Agua en Vaca Muerta: el reúso gana peso…", 29 ago 2026 (extracto) | Prensa (sobre informe de consultor) | https://www.ambito.com/energia/agua-vaca-muerta-el-reuso-gana-peso-el-costo-la-subida-del-canon-y-la-logistica-n6316223 |
| S27 | Secretaría de Energía / Mesa Vaca Muerta — Proyecto "Agua Distribuida", oct 2018 (extracto) | Documento técnico público | http://www.energia.gob.ar/contenidos/archivos/Reorganizacion/mesa_vaca_muerta/submesas/sub_mesa_2/10/Ingenieria_SIMA_Proyecto_Agua_Distribuida_Mesa_Vaca_Muerta_Oct18.pdf |
| S28 | Guiñazu et al. — "An Agile Approach to Optimize Sand Logistics in Hydraulic Fracturing Operations", SPE LAUR, Neuquén, abr 2026 (solo resumen) | Paper | https://onepetro.org/SPELAUR/proceedings-abstract/26LAUR/26LAUR/D011S002R002/797800 |
| S29 | Mejor Energía — "YPF inaugura un nuevo RTIC en Neuquén…", 13 ago 2025 (extracto) | Prensa | https://www.mejorenergia.com.ar/noticias/2025/08/13/4489-ypf-inaugura-un-nuevo-rtic-en-neuquen-para-operacion-mantenimiento-y-logistica-de-vaca-muerta |
| S30 | El Destape — "Cómo es por dentro el RTIC…", 30 dic 2024 (extracto) | Prensa | https://www.eldestapeweb.com/economia/energia/como-es-por-dentro-el-rtic-con-el-que-ypf-controla-vaca-muerta-desde-puerto-madero-2024123017352 |
| S31 | EconoJournal — Altave video analytics en Vaca Muerta (extracto) | Prensa | https://econojournal.com.ar/oilgas/del-monitoreo-a-la-productividad-como-un-video-analytics-de-altave-busca-optimizar-las-operaciones-de-vaca-muerta/ |
| S32 | Solaris Oilfield — Investor Presentation, ene 2020 (extracto) | Proveedor / inversores (EE. UU.) | https://ir.solarisoilfield.com/~/media/Files/S/Solaris-IR/reports-and-presentations/soi-investor-presentation-2020-1-07.pdf |
| S33 | AOGR — "Real-Time Data Collection Optimizes Proppant Logistics" (extracto) | Prensa técnica (EE. UU.) | https://www.aogr.com/magazine/cover-story/real-time-data-collection-optimizes-proppant-logistics |
| S34 | Hart Energy — "Optimizing Frack Sand's Last Mile" (extracto) | Prensa técnica (EE. UU.) | https://www.hartenergy.com/exclusives/optimizing-frack-sands-last-mile-31270 |
| S35 | LogistixIQ — "Frac Sand Delivery Flow" (extracto) | Proveedor (EE. UU.) | https://logistixiq.com/frac-sand-delivery/ |
| S36 | PropX — Logistics / PropConnect (extracto) | Proveedor | https://www.propx.com/services/logistics/ |
| S37 | PropX — Services (extracto) | Proveedor | https://www.propx.com/services/ |
| S38 | App Store — PropCon Supervisor (historial de versiones) (extracto) | Tienda de apps | https://apps.apple.com/pg/app/propcon-supervisor/id6739132228 |
| S39 | Google Play — PropCon Driver (extracto) | Tienda de apps | https://play.google.com/store/apps/details?hl=en_CA&id=com.propx.driverapp |
| S40 | SAP Help — Freight Order (A2X), API_FREIGHTORDER, S/4HANA Cloud | Documentación oficial | https://help.sap.com/docs/SAP_S4HANA_CLOUD/588780cab2774a7ab9fffca3a7f919fe/4ca2bf7c61f541e290f948cfd9b785e5.html |
| S41 | SAP Help — Transportation Order API (on-premise). **No se pudo leer: la página requiere JavaScript** | Documentación oficial | https://help.sap.com/docs/SAP_S4HANA_ON-PREMISE/f5d3e1005efd4e86acf9a65abf428082/02b1184a9de64014aa8cd07a71680d7c.html |
| S42 | Cognite — Industrial Knowledge Graph (extracto) | Proveedor | https://www.cognite.com/en/industrial-knowledge-graph |
| S43 | Cognite — Atlas AI (extracto) | Proveedor | https://www.cognite.com/en/product/atlas |
| S44 | Cognite — Caso WellView con NOC (extracto) | Proveedor | https://www.cognite.com/en/resources/customer-stories/drill-down-smarter-how-cognite-built-the-chatgpt-for-wellview-data |
| S45 | Cognite Docs — Oil and Gas Data Model reference (extracto) | Documentación oficial | https://docs.cognite.com/cdf/deploy/cdf_toolkit/references/packages/oil_gas_data_model |
| S46 | OCEL Standard — Provisional Celonis Upload (extracto) | Académico | https://www.ocel-standard.org/tool-support/software/provisional_celonis/ |
| S47 | Celonis Community — soporte de OCEL (extracto; foro) | Foro | https://community.celonis.com/general-product-q-a-2/celonis-support-for-ocel-standard-5575 |
| S48 | Koren et al. — "OCEL 2.0 Resources" (arXiv 2403.01982) (extracto) | Académico | https://arxiv.org/html/2403.01982 |
| S49 | Halliburton — Sand and logistics (extracto) | Proveedor | https://www.halliburton.com/en/completions/stimulation/sand-logistics |
| S50 | WSJ, 12 nov 2014 — "Halliburton 'War Room' Tracks Sand Shipments" (copia PDF en sitio de ICS) (extracto) | Prensa (EE. UU., 2014) | https://indconsys.com/wp-content/uploads/2026/03/Halliburton-%E2%80%98War-Room-Tracks-Sand-Shipments-for-Fracking-Industry-WSJ-1-2.pdf |
| S51 | VM Connect (EJN) — sitio | Proveedor | https://vmconnect.ejnassistance.com/ |
| S52 | LinkedIn, Daniel F. Rey (EJN) — post sobre VM Connect, 12 ago 2026 (extracto) | Red social (proveedor) | https://es.linkedin.com/posts/ejnseguros_vacamuerta-log%C3%ADstica-transporte-activity-7493324790020292609-jmeL |
| S53 | Latin Energy Group (reproduce EconoJournal, 9 sep 2026) — Peduzzi y HYDRA (extracto) | Prensa | https://www.lenergygroup.com/la-logistica-que-sostiene-a-vaca-muerta-como-peduzzi-prepara-la-escala-que-viene/ |
| S54 | LinkedIn — Andes Tracer (página de empresa) (extracto) | Red social (proveedor) | https://linkedin.com/company/andes-tracer |
| S55 | LinkedIn, Avancargo — implementación con Vista (extracto) | Red social (proveedor) | https://es.linkedin.com/posts/avancargo_avancargo-vistaenergy-log%C3%ADsticaeficiente-activity-7237787667629785089-22Tp |
| S56 | Bloomberg Línea — "El tren de US$500 millones…", 11 sep 2026 (extracto) | Prensa | https://www.bloomberglinea.com/economia/el-tren-de-us500-millones-que-podria-multiplicar-por-60-la-carga-de-vaca-muerta/ |
| S57 | Argentina.gob.ar — Reactivación del Tren Norpatagónico (extracto) | Oficial | https://www.argentina.gob.ar/noticias/tren-norpatagonico-en-bahia-blanca-el-gobierno-nacional-anuncio-la-reactivacion-del |
| S58 | Datos Argentina — Datos de fractura de pozos de hidrocarburos (Adjunto IV); CSV de actualización diaria, modificado el 22/24-11-2026; "datos preliminares sujetos a revisión" (extracto). **La URL citada en el PDF interno (…/energia-datos-fractura-pozos-hidrocarburos-adjunto-iv) devolvió 404** | Oficial | https://datos.gob.ar/dataset/datos-de-fractura-de-pozos-adjunto-iv |
| S59 | Análisis Digital — "La demanda de arena de Vaca Muerta crece…", 4 ago 2026 (extracto) | Prensa | https://www.analisisdigital.com.ar/economia/2026/08/04/la-demanda-de-arena-de-vaca-muerta-crece-y-entre-rios-se-consolida-como-proveedor-clave-para-el-shale |
| S60 | LM Neuquén (+e) — "Arenas de Vaca Muerta: la evolución de la logística de última milla", 23 mar 2024 (extracto) | Prensa | https://mase.lmneuquen.com/vaca-muerta/arenas-vaca-muerta-la-evolucion-la-logistica-ultima-milla-n1101331 |
| S61 | Shale24 — Simul frac, continuous pumping y walking rigs (extracto) | Prensa | https://www.shale24.com/oil-gas/simul-frac-continuous-pumping-walking-rigs-como-son-3-tecnologias-aceleraran-produccion-vaca-muerta-2026-n427 |
| S62 | Portal del Petróleo — Equipos de fracturamiento hidráulico, parte II (frac van) (extracto) | Divulgación técnica | https://portaldelpetroleo.com/equipamiento-para-ejecucion-de-fractura-hidraulica-parte-ii/ |
| S63 | Documento interno — FlowIQ L17, Proyecto Logística v2 (texto extraído) | Interno | `docs/FlowIQ_L17_Proyecto_Logistica_v2.txt` |
| S64 | LinkedIn — perfil de un Field Engineer de Wireline en Neuquén (cuadrilla de 4–5 personas en plug & perf) (extracto) | Red social (individual) | https://linkedin.com/in/javier-eylenstein |

**No re-verificado en esta consulta:** el GIS de hidrocarburos de Neuquén (ref. [14] del PDF interno).
