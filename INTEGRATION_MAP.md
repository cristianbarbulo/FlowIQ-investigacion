# FlowIQ L17 — Mapa de integración

Fecha: 2026-12-06. Las fuentes [S#] remiten a la tabla de fuentes de `INDUSTRY_RESEARCH.md`. Las capacidades de terceros se detallan en `COMPETITIVE_MATRIX.csv`.

## Principios

1. **No reemplazar el sistema de registro ni su optimizador.** FlowIQ lee, concilia y devuelve evidencia o enlaces al sistema donde se ejecuta la acción [S63].
2. **Solo lectura hasta la etapa 5 del piloto.** No hay escritura automática sobre sistemas del cliente. Nunca hay escritura hacia OT: SCADA, PLC, data van, control de silos o blender [S63].
3. **Conectar por evidencia, no por marca.** Que un proveedor exista no prueba que la operadora lo tenga ni que exponga datos. Antes de cada conector hay que relevar:
   - el dueño del sistema;
   - el diccionario de datos y una muestra autorizada;
   - los identificadores, la frecuencia, los permisos, la retención y el costo de acceso [S63].
4. **Dos relojes por registro:** tiempo efectivo del evento y tiempo de ingesta. Además, la versión del plan vigente al decidir.
5. **Si un dato falta por una integración, no se le pregunta al ingeniero de turno.** Se abre una incidencia de integración [S63].
6. **Primero carga histórica, después sincronización incremental.**

## Sistemas, datos y modo de acceso

Las columnas **Lectura** y **Escritura** indican qué hace FlowIQ.

| # | Sistema (dueño típico) | Qué datos tomar | Lectura | Escritura | Interfaz documentada públicamente | Riesgos / desconocidos |
|---|---|---|---|---|---|---|
| 1 | **Programa de sets y completación** (planificación de completación de la operadora; puede ser planilla, herramienta interna o servicio externo como nonlinear [S19]) | Pad, pozo, set asignado, ventana planificada y real, etapas previstas, modalidad zipper o simul, DTM, **cada revisión con su timestamp** | Sí | No | No documentada. Formato desconocido | Es el dato más crítico y el menos público. Sin versiones del plan no se puede saber qué se sabía al decidir |
| 2 | **Ejecución de fractura / data van** (empresa de servicios: Halliburton, SLB, Calfrac, Tenaris, SPI [S11]) | Inicio y fin de etapa, arena bombeada por etapa, paradas y causa, horas de bombeo | Sí, vía la operadora | No, nunca | No documentada para terceros. Halliburton declara software integrado sin API pública [S49] | El acceso depende del contrato operadora–servicio. No asumir formato |
| 3 | **TMS / torre de control / FSM** (Avancargo [S9][S10], VM Connect [S51], HYDRA [S53], TMS de la empresa de fractura) | Orden, viaje, camión, carga, origen y destino, ETA, geocerca de ingreso, espera, descarga, estado, certificación | Sí | No en el MVP. Más adelante, como máximo enlace o comentario con aprobación | Avancargo anuncia API REST, MCP y CSV/Excel [S9][S10]. VM Connect ofrece exportación completa; API no documentada [S51]. PropConnect: API no documentada [S36] | Endpoints y alcance a confirmar por contrato. El GPS no prueba recepción ni autorización [S63] |
| 4 | **Inventario y consumo en locación** (silos o cajas: proveedor de última milla como NRG [S60]; inventario de la empresa de fractura) | Stock por malla o lote, capacidad, recepciones, consumo por etapa | Sí | No, nunca hacia control de silos | No documentada | Conciliar unidades, mallas y balance de masa. El stock total oculta faltantes por tipo [S1, L07] |
| 5 | **Abastecimiento de arena** (compras + arenera + hubs) | Pedidos por origen y malla, capacidad diaria por origen, stock en hubs | Sí | No | No documentada | Precios y volúmenes son información sensible. No compartir entre empresas (Ley 27.442) [S63] |
| 6 | **Agua** (coordinación de agua) | Volumen en piletas o tanques, caudal de reposición, ventanas | Sí, si existe | No | No documentada. No hay registro público desagregado [S26] | En el MVP se representa como restricción externa [S63] |
| 7 | **Cuadrillas y habilitaciones** (empresas de servicio, HSE, control documental) | Ventanas de turno por línea (wireline, coiled tubing, flowback, montaje), disponibilidad, habilitaciones vigentes | Sí, con datos personales mínimos | No | Avancargo valida documentación y aptitud de unidades [S10]. HYDRA tiene una matriz documental por operadora [S53] | Datos personales (Ley 25.326). No usar para evaluar personas [S63] |
| 8 | **ERP / TM / contratos** (Finanzas, Compras) | Tarifas, cargos de espera o estadía, penalidades, facturas, órdenes de flete | Sí | No | SAP S/4HANA Cloud: `API_FREIGHTORDER`, OData V4, con entidades FreightOrder, Stop, Stage, Event y Charges [S40]. On-premise: no verificado [S41] | Qué edición y módulo usa cada operadora: desconocido. Imprescindible para monetizar; sin estos datos, todo costo queda como hipotético |
| 9 | **Centro de operaciones de la operadora** (RTIC de YPF [S29][S30] u otros) | Eventos y alertas ya generados, decisiones registradas | Sí, si se autoriza | No | No documentada | Puede ya cubrir parte de la propuesta. Relevar antes de construir |
| 10 | **Video en locación** (Altave HARPIA [S31]) | Tiempos de ingreso, espera y descarga en locación | Opcional | No | No documentada | Solo si ya está instalado. No es requisito |
| 11 | **Analítica industrial** (Seeq [S7], Cognite [S42][S43], Celonis [S46]) | Si ya existen: grafo de contexto, decisiones registradas, logs de proceso | Opcional | Opcional a futuro: publicar resultados como dataset | Cognite: modelo O&G con vistas SAP, PI, OPC UA [S45]. Celonis: carga OCEL provisional y manual [S46] | Si el cliente ya tiene una de estas plataformas, **integrar o no vender** [S63] |
| P1 | **Adjunto IV** (Secretaría de Energía) | Por pozo: etapas, arena nacional e importada (t), agua (m³), fechas de inicio y fin de fractura, potencia, empresa informante | Sí, CSV de actualización diaria | — | Datos Argentina [S58]. **La URL del PDF interno devuelve 404**; usar la de [S58] | "Datos preliminares sujetos a revisión". Es histórico por pozo, no un plan horario |
| P2 | **GIS de hidrocarburos de Neuquén** | Pozos y capas geográficas | Sí | — | Anunciado en el PDF interno; **no re-verificado el 2026-12-06** | No implica rutas transitables ni stock [S63] |

## Orden de integración propuesto

La lógica es: primero lo que permite **reconstruir una excepción** (qué cambió y qué recursos quedaron fuera de ventana); después lo que permite **monetizarla**.

| Orden | Sistemas | Por qué en ese lugar | Condición para avanzar |
|---|---|---|---|
| 0 | Adjunto IV (P1) | Contexto y calibración de escala para el laboratorio, sin acceso privado | Archivo descargado con hash, fecha y filtros |
| 1 | Programa de sets **con revisiones** (#1) + ejecución de etapas (#2) | Sin esto no hay "cambio de programa" que analizar | Muestra de 8–12 semanas con versiones del plan [S63] |
| 2 | TMS / FSM / torre de control (#3) | Permite ver qué camiones y servicios quedaron fuera de ventana | Mapa de identificadores viaje ↔ pad/pozo ↔ set aprobado |
| 3 | Inventario y consumo (#4) + abastecimiento (#5) | Distingue un faltante real de una cola o sobrestock | Balance de masa por malla conciliado |
| 4 | Cuadrillas (#7) + agua (#6) | Completa la sincronización que pide L17 | Datos mínimos; revisión de privacidad |
| 5 | ERP / contratos (#8) | Pasa de "horas" a "dinero" | Finanzas valida la regla de imputación [S63] |
| — | #9, #10 y #11 | Relevar antes de la etapa 1: pueden volver redundante a FlowIQ | Entrevista con el dueño del sistema |

Este orden coincide con el del PDF interno (plan → TMS/FSM → inventario → cuadrillas → ERP) [S63]. Agrega dos cosas: la ejecución del data van junto al plan, y un relevamiento previo de las plataformas que ya podrían cubrir la propuesta.

## Lectura frente a escritura por etapa del piloto

| Etapa [S63] | Lectura | Escritura |
|---|---|---|
| 0–2 Descubrimiento, auditoría y laboratorio | Exportaciones autorizadas y datos públicos | Solo en el almacén propio de FlowIQ (separado por cliente) |
| 3–4 Piloto en modo sombra y evaluación | Lectura incremental | Ninguna hacia sistemas del cliente. Las recomendaciones se registran, no se ejecutan |
| 5 Operación asistida | Lectura incremental | Opcional, con aprobación de seguridad: enlace o comentario en el ticket o servicio del FSM. **Cambios del plan, despachos o pedidos los ejecuta un humano en el sistema original** |
| Siempre | — | Prohibido: escribir en SCADA, PLC, data van, silos o blender; modificar el programa de sets; despachar camiones |

## Claves de unión mínimas (a validar con datos reales)

- **Pozo y pad:** el identificador oficial del Adjunto IV frente al ID interno de la operadora. Requiere una tabla de correspondencia aprobada.
- **Set:** el ID de flota de la empresa de servicios frente al nombre usado en el plan.
- **Viaje y orden:** el ID del TMS frente a la orden de flete del ERP, si existe [S40].
- **Lote o malla de arena:** el remito o ticket frente al registro de recepción en silo.
- **Tiempo:** zona horaria explícita; tiempo del evento frente al tiempo de ingesta.

Si un enlace es incierto, se etiqueta como incierto; **no se infiere como hecho** [S63].

## Preguntas abiertas antes de programar conectores

1. ¿En qué sistema y formato se publica el programa de sets? ¿Guarda versiones?
2. ¿La operadora recibe los datos del data van por etapa? ¿Con qué latencia?
3. ¿Qué TMS o torre de control usa la operadora para arena? ¿Lo opera ella o el proveedor de fractura?
4. ¿El contrato con el TMS permite que un tercero lea los datos (API o export)? ¿Con qué costo?
5. ¿Las esperas de set, camión y cuadrilla se facturan aparte o están incluidas en la tarifa? [S8][S51]
6. ¿Existe ya un registro de decisiones y motivos (RTIC, Seeq, Cognite u otro)?
