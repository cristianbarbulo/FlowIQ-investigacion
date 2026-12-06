# FlowIQ L17 — Investigación V3 (Vaca Muerta Build 2026)

Fecha de acceso de todas las fuentes: **2026-12-06**. Rama: `research-l17-v3`.
Matriz asociada: `COMPETITIVE_MATRIX_V3.csv`.

## 0. Cómo leer este documento

- **Cada ficha** tiene los mismos campos: Fuente, Autor/org, Fecha, URL, Qué demuestra, Qué no demuestra, Cómo afecta al diseño, Hipótesis que respalda y Riesgos.
- **Lectura.** Se indica si la fuente se leyó completa en esta pasada, si solo se leyó el extracto del buscador o si el dato viene de `INDUSTRY_RESEARCH.md` (misma fecha) sin volver a verificarlo.
- **Proveedores.** Lo que dice un proveedor es una afirmación del proveedor, no un resultado auditado. Las métricas de proveedores se citan como "autodeclaradas".
- **Clases de evidencia** (columna `evidence_class` de la matriz). Cada fila tiene una sola clase: la evidencia pública más fuerte de que **algún competidor de esa fila** ya ofrece la capacidad. El detalle por proveedor está en cada celda. La columna `flowiq_target` es un objetivo de diseño, no evidencia.
  - `confirmed`: la fuente primaria lo documenta públicamente. Incluye autodeclaraciones de proveedor.
  - `partial`: documentado solo en parte, de forma indirecta o sin el alcance que pide la fila.
  - `not_public`: no aparece en las fuentes públicas consultadas. No prueba que no exista.
  - `unknown`: no se pudo determinar.
- **Ausencia.** "No se encontró" significa que no apareció en lo consultado, no que no exista.

### Hipótesis de diseño referidas en las fichas

| ID | Hipótesis |
|---|---|
| H-A | Visibilidad, inventario en tiempo real, pronóstico de 24 h, TMS, FSM y redespacho ya los cubren terceros. FlowIQ debe leer esos datos y no competir en esas capas. |
| H-B | La unidad de valor de FlowIQ es la **corrección verificable de un supuesto del modelo operativo**, construida a partir de decisiones de excepción capturadas: decisión, contexto, supuesto y resultado. |
| H-C | Un filtro explícito de aplicabilidad reduce recomendaciones espurias frente a recuperar "la experiencia más parecida" sin filtro. |
| H-D | Una corrección se acepta solo si **el mismo optimizador o planificador**, re-ejecutado con el supuesto corregido, mejora en un replay con los mismos shocks y con criterios congelados antes de evaluar. |
| H-E | La IA propone y explica usando herramientas deterministas, y decide el responsable humano. El beneficio de combinar humano e IA no se presume: se mide. |
| H-F | Compartir experiencias entre organizaciones requiere propósito declarado, campos bloqueados y una relación existente entre las partes. Su beneficio se mide, no se supone. |
| H-G | En una demo de 2 + 2 minutos conviene mostrar un caso completo que funcione, con sus límites explícitos. |

---

## 1. Catálogo oficial de Vaca Muerta Build — L17

- **Fuente:** "Los desafíos" (catálogo) y página principal del evento. Lectura completa en esta pasada; la sección de preguntas frecuentes no se pudo extraer.
- **Autor/org:**
  - Catálogo: SPE Patagonia e IA Lab.
  - Evento: lo organizan SPE Patagonia, YoRobot, IA Lab y Oil & Gas Awards Argentina.
- **Fecha:** evento el miércoles 9 de diciembre de 2026. La página no muestra fecha de publicación.
- **URL:** https://vacamuertabuild.com.ar/desafios ; https://vacamuertabuild.com.ar/
- **Qué demuestra:**
  - **Texto exacto de L17**, dentro de "Los otros 20 temas de Logística" (no es una de las fichas desarrolladas): "**L17 · Fractura y abastecimiento** Cómo sincronizar sets, arena y cuadrillas. Cuando cambia el programa de un set, los camiones y las cuadrillas pueden llegar antes o después de la ventana de trabajo. De dónde sale: Aporte de la inscripción."
  - **Vertical Logística:** "Compras, stock, transporte y coordinación hasta la locación." El catálogo agrega: "El desafío es decidir a tiempo qué reponer, qué entrega mover o qué información falta para coordinar un viaje."
  - **Formato de las demos:** "Las demos son de 13 a 14, con tres mesas de jurado a la vez, una por vertical". Cada equipo tiene "2 minutos para mostrar la solución y 2 de preguntas". Hay un ganador por vertical, que se anuncia en el cierre, de 18 a 20.
  - **Criterios del jurado (sin pesos numéricos):**
    - "Solución y demo": "Es lo que más pesa".
    - "Problema real".
    - "Potencial de adopción": "¿Una operadora o una empresa de servicios podría probarlo en un piloto?".
    - "Uso de la IA", que incluye "¿Aporta una idea o un enfoque nuevo, o repite algo que ya existe?".
  - **Qué llevar a la presentación:** "qué datos usaron, qué pudieron mostrar en la jornada y qué quedaría por validar en campo".
  - **Horario y equipos:** el hackathon va de 08:00 a 14:00. "La dinámica y la conformación de los equipos se anuncian antes del evento." Cada equipo trabaja sobre un solo desafío.
  - **Plantilla para un desafío propio:** incluye el campo "Un buen resultado a las 12:30".
  - **Ideas de la inscripción** relacionadas con L17:
    - "Coordinar sets de fractura, arena y cuadrillas entre empresas para recuperar etapas no ejecutadas."
    - "Anticipar faltantes de arena de fractura combinando inventario, consumo y llegada prevista de camiones."
  - **Jornada técnica de la tarde:** a las 15:40 hay un bloque titulado "El camino de la arena y VeLO, con Rubén Etcheverry".
- **Qué no demuestra:**
  - **Desarrollo previo: PENDIENTE DE CONFIRMACIÓN.** No se encontró una regla que permita ni prohíba llegar con código o prototipo hecho antes del evento. Hay indicios de que se espera construir durante la jornada, pero no son una regla:
    - el campo "Un buen resultado a las 12:30";
    - la nota de prensa de InNeuquén (24 nov 2026), según la cual los participantes "deberán avanzar desde la identificación del problema hasta la construcción de una demostración".
  - Pesos numéricos de cada criterio y composición de la mesa de Logística.
  - Qué datos proveerá la organización.
  - Qué es VeLO: no se investigó.
  - **Cupo, sin confirmar:** InNeuquén informa un máximo de 60 participantes; Condor Nest (5 dic 2026) informa "más de 400 inscriptos y 49 equipos armados". Ninguna de las dos es fuente oficial y no coinciden.
- **Cómo afecta al diseño:**
  - **Contenido de la demo:** un solo caso de L17, completo, que funcione en vivo en menos de 2 minutos. Debe decir qué datos son reales (Adjunto IV), cuáles son simulados y qué falta validar en campo.
  - **Novedad:** el criterio sobre novedad castiga repetir lo que hacen Sentinel o Avancargo (ver fichas 2 y 3). El diferencial tiene que ser visible en la demo.
  - **Solapamientos:** L17 se pisa con L02 (reprogramar entregas), L07 (arena por etapa) y L03 (vigencia del aviso de despacho). Conviene enmarcar el caso como "cambia el programa del set y el supuesto del planificador queda desactualizado".
  - **Adopción:** "potencial de adopción" pide un piloto posible. La arquitectura debe ser de solo lectura y no exigir integración profunda.
- **Hipótesis que respalda:** H-G; da contexto a H-A (el jurado preguntará qué hay de nuevo).
- **Riesgos:**
  - Si el reglamento exige desarrollar todo durante el evento, el laboratorio de este repo no puede presentarse como producto. Hay que preguntar a la organización antes del 9 de diciembre y tener un plan construible en la mañana.
  - Otros equipos probablemente elijan "anticipar faltantes de arena". Hay riesgo de que el jurado compare FlowIQ con un tablero de stock.
  - L17 es una ficha breve: el jurado puede esperar "sincronizar despacho" y no "mejorar supuestos del modelo".

## 2. Liberty Energy — Sentinel

- **Fuente:**
  - Páginas "Production and Engineering" (Liberty Digital Ecosystem) y "Streamlining Proppant Logistics with Sentinel" (resource library). Lectura completa en esta pasada.
  - Complementos: "Sand and Logistics" (lectura completa) y el one-pager de Sentinel en PDF (texto extraído con `pdftotext`).
- **Autor/org:** Liberty Energy (proveedor, EE. UU.).
- **Fecha:** las páginas no tienen fecha; la ruta del one-pager es `2024/02`.
- **URL:**
  - https://libertyenergy.com/technology/production/
  - https://libertyenergy.com/resource-library/streamlining-proppant-logistics-with-sentinel/
  - https://libertyenergy.com/completion-services/sand-and-logistics/
  - https://libertyenergy.com/wp-content/uploads/2024/02/Sentinel-one-pager.pdf
- **Qué demuestra** (todo autodeclarado):
  - **Datos que usa:** "live inventory and consumption information for proppant, chemicals, and LPI CNG".
  - **Pronóstico:** "accurately forecasts on-site proppant volumes for the next 24 hours". Usa inventario, tendencia de consumo, cantidad y ubicación de camiones, espera en planta de carga, tránsito y clima.
  - **Despacho:** con esa información, la "central dispatch team can reallocate trucks as needed, adjusting pick-up locations or adding drivers to create an optimal regional plan".
  - **Flujo del one-pager:** pronóstico del trabajo → "24-hour logistics plan" → especialistas que "monitor and reroute proppant loads during well-site downtime". Ante una parada no planificada, "may pause need for inbound deliveries"; al reanudar, "instantly resume ordering and routing".
  - **Datos propios:** "Eliminates need for third party data aggregators".
  - **Métricas autodeclaradas:** −90% de downtime de entrega de proppant, −35% de choferes por trabajo y −33% de tiempo por carga entregada.
  - **Alcance:** "Maintain optimal inventory levels on all Liberty fleets". Es un sistema de Liberty para sus propias flotas.
  - **Página de la resource library:** solo trae un párrafo y un enlace "Read the URTeC Paper Summary".
- **Qué no demuestra:**
  - Qué algoritmo usa y con qué línea base mide sus resultados.
  - Si registra el razonamiento de las decisiones de despacho o aprende de ellas.
  - Si corrige los supuestos de su pronóstico.
  - Si está disponible para terceros o si opera en Argentina.
  - Qué paper URTeC cita. `INDUSTRY_RESEARCH.md` ubicó SPE-217831-MS (HFTC 2024), pero no se confirmó que sea el mismo.
- **Cómo afecta al diseño:** FlowIQ no construye inventario en tiempo real, pronóstico de 24 h ni redespacho. Su objeto de trabajo es la diferencia entre lo que el plan suponía y lo que pasó, y qué supuesto conviene corregir, sobre datos como los que Sentinel produce.
- **Hipótesis que respalda:** H-A.
- **Riesgos:**
  - Si la demo muestra stock, pronóstico y camiones en un mapa, el jurado puede responder "esto ya existe".
  - Las métricas de Sentinel no son comparables con las del laboratorio: tienen otra línea base, son de EE. UU. y son autodeclaradas.

## 3. Avancargo — TMS, FSM (Task Manager) y Control Tower 4PL

- **Fuente:** páginas oficiales.
  - Leídas completas en esta pasada: home, Task Manager (FSM), TMS y el documento para LLM `oil-gas.txt` del propio sitio.
  - Control Tower 4PL: solo extracto del buscador.
- **Autor/org:** Avancargo SA (proveedor argentino).
- **Fecha:** sin fecha en las páginas. `oil-gas.txt` menciona operaciones de 2025–2026.
- **URL:**
  - https://avancargo.com/
  - https://avancargo.com/servicios-saas-fsm/
  - https://avancargo.com/servicios-saas/index.html
  - https://avancargo.com/servicios-4pl/ (extracto)
  - https://www.avancargo.com/llm/oil-gas.txt
- **Qué demuestra** (autodeclarado):
  - **Ecosistema:** Control Tower 4PL, FSM, TMS y 3PL. Declara "+125.000 camiones fiscalizados", "+2.000 dadores de carga" y "+120 integraciones GPS y satelitales".
  - **FSM (Task Manager):**
    - Órdenes de servicio con "Asignación manual o automática por recurso o proveedor" y con "prioridades y ventanas temporales".
    - App de campo offline, con registro de "notas, incidencias y observaciones".
    - Evidencias digitales y certificación.
    - KPIs, entre ellos "Cumplimiento de ventanas horarias y SLAs" y "Tiempos improductivos y esperas".
  - **TMS:** viajes, proveedores, flota, documentación, tracking y emisiones de CO₂eq.
  - **Integraciones declaradas:** "API REST, MCP, CSV / Excel, ERP / SAP / Oracle, Power BI, LLMs (OpenAI, Anthropic, Google Gemini, Grok, etc.)" y un "Copiloto IA". Según `oil-gas.txt`, el MCP permite conectar agentes de IA para "consultar tareas", "detectar excepciones", "identificar desvíos" y "responder preguntas operativas".
  - **Módulo de arena de fractura** (`oil-gas.txt`):
    - Stock en origen, depósito y pozo, y movimientos entre ubicaciones.
    - Reglas de negocio configurables: "niveles mínimos de stock", "consumo esperado", "prioridad de pozos", "ventanas de abastecimiento".
    - "Anticipación de desabastecimiento" a partir de stock, consumo y viajes en tránsito.
    - Certificación del abastecimiento.
    - Experiencia declarada: "Durante 2025 y 2026 Avancargo participó en operaciones de primera milla de abastecimiento de arena para PAE".
  - **4PL con Vista Energy** (extracto): de 4 a 12 servicios en pozo fiscalizados; más de 80 unidades y servicios coordinados por día; más de 70 empresas satelitales integradas.
- **Qué no demuestra:**
  - **API:** no se encontró una referencia pública de la API (endpoints, autenticación, esquemas ni límites). El GitHub de la organización tiene 2 repositorios públicos sin relación con esa API. **No se infieren endpoints.**
  - **Programa del set:** no está documentado que el módulo de arena reciba el programa del set ni sus revisiones.
  - **Redespacho:** no está documentado que optimice el redespacho.
  - **Decisiones:** no está documentado que registre el razonamiento de una decisión ni que corrija supuestos del modelo.
  - Las métricas son autodeclaradas.
- **Cómo afecta al diseño:**
  - Avancargo es el competidor local más cercano y también un posible socio o fuente de datos.
  - FlowIQ no debe presentarse como TMS, FSM ni "anticipador de faltantes de arena": Avancargo ya publica las tres cosas.
  - La integración en la demo se muestra como "adaptador de lectura sobre CSV/export, con API por confirmar con el proveedor", nunca con endpoints inventados.
  - La frase de `oil-gas.txt` "La inteligencia artificial resulta más útil cuando conoce: qué estaba planificado; qué ocurrió…" confirma que los datos de ejecución existen en estas plataformas. Lo que FlowIQ agrega es qué supuesto falló y si corregirlo mejora el plan.
- **Hipótesis que respalda:** H-A y H-B (indirectamente).
- **Riesgos:**
  - Con el MCP de Avancargo, otro equipo o el propio proveedor puede montar un copiloto conversacional. Lo conversacional no diferencia.
  - Una afirmación falsa sobre la integración restaría credibilidad ante un jurado local.

## 4. Seeq — Decision Capital y Seeq Intelligence

- **Fuente** (ambas leídas completas en esta pasada):
  - Blog "Decision Capital: The Compounding Advantage Behind Industrial AI".
  - Press release "Introducing Seeq Intelligence".
- **Autor/org:**
  - Blog: Steve Evangelista, VP of Product, Seeq.
  - Press release: Sydney DeLosh, Seeq (Seattle).
- **Fecha:** blog del 18 sep 2026; press release del 3 mar 2026.
- **URL:**
  - https://www.seeq.com/resources/blog/decision-capital-the-compounding-advantage-behind-industrial-ai/
  - https://www.seeq.com/resources/press-releases/introducing-seeq-intelligence/
- **Qué demuestra:**
  - **Seeq Intelligence** aplica IA a "real-time operational data, institutional knowledge, domain expertise, prior actions, and decision history". Incluye:
    - "Agent Q" (analista en lenguaje natural);
    - "Build Your Own Agent";
    - "Agent Extensibility": conexiones agente a agente que permiten "initiate workflows and automate actions";
    - "Document Access".
    - Según el press release, está disponible desde su lanzamiento e incluye el paquete Seeq Enterprise.
  - **Decision Capital:**
    - Lo definen como "trusted data, verified analytics, operating context, expert judgment, decision rationale, actions taken, and outcomes achieved".
    - Se captura "as a natural by-product of experts doing their work, not as a separate documentation exercise".
    - Las recomendaciones "should be reviewable by experts, traceable… and subject to human confirmation before action".
    - Se apoya en un "emergent knowledge graph" que no exige definir antes una ontología.
  - **Análisis interno citado:** en 4 flujos de decisión de maquinaria de oil & gas se usaron 77 fuentes que no son series de tiempo y participaron 21 roles. No está publicado.
- **Qué no demuestra:**
  - Aplicación a logística de arena o a la sincronización de sets.
  - Un filtro de aplicabilidad explícito.
  - Que reutilizar decisiones mejore resultados medidos con un diseño controlado: los casos que cita son autodeclarados.
  - Presencia en Vaca Muerta.
- **Cómo afecta al diseño:**
  - **La tesis "capturar el juicio experto y las decisiones como subproducto del trabajo" no es nueva.** Ante el criterio "¿repite algo que ya existe?", FlowIQ tiene que acotarse a tres cosas:
    1. el objeto que se aprende es un supuesto del modelo operativo de abastecimiento;
    2. la prueba de antes y después usa el mismo optimizador;
    3. el filtro de aplicabilidad rechaza explícitamente lo que no aplica.
  - Se adoptan los principios que Seeq publica: trazabilidad hasta los datos y confirmación humana antes de actuar.
- **Hipótesis que respalda:** H-B (existe mercado para la categoría) y H-E.
- **Riesgos:** afirmar "primer sistema que aprende de decisiones operativas" sería falso y fácil de refutar.

## 5. Cognite — visión de alto nivel

- **Fuente:** páginas de producto "Cognite Atlas AI" e "Industrial knowledge graph". Ambas leídas completas en esta pasada.
- **Autor/org:** Cognite (proveedor).
- **Fecha:** sin fecha en las páginas.
- **URL:** https://www.cognite.com/en/product/atlas ; https://www.cognite.com/en/industrial-knowledge-graph
- **Qué demuestra** (autodeclarado):
  - **Contexto:** los agentes de Atlas AI razonan sobre el Industrial Knowledge Graph y "cite the exact data behind every response".
  - **Aprendizaje acumulado:** "expert guidance becomes reusable AI skills, while validated recommendations and outcomes inform future analysis".
  - **Gobernanza:** controles de acceso y de acción.
  - **Caso Aker BP:** un agente arma y ejecuta estudios "what-if" en un simulador.
  - **Flujo de datos:** extractor → API de ingesta → capa raw → transformaciones Spark SQL → modelo de datos.
- **Qué no demuestra:**
  - Casos de logística de arena.
  - Garantía de que el acceso a OT sea de solo lectura: los agentes también "execute".
  - Un filtro de aplicabilidad.
  - Costos y resultados auditados.
- **Cómo afecta al diseño:**
  - Cada recomendación de FlowIQ debe citar los eventos y parámetros que la sostienen.
  - No construir un grafo de conocimiento general: alcanza con un log de eventos con objetos (ficha 10).
- **Hipótesis que respalda:** H-B y H-E.
- **Riesgos:** "compounding knowledge" es un mensaje común entre proveedores, así que el jurado puede verlo como un lugar común.

## 6. PropX — PropConnect

- **Fuente:**
  - Página "Logistics Management" de PropX y página "Sand and Logistics" de Liberty. Ambas leídas completas en esta pasada.
  - Las notas de versión de las apps (App Store y Google Play) vienen de `INDUSTRY_RESEARCH.md` y no se volvieron a verificar.
- **Autor/org:** PropX, subsidiaria de Liberty: "In 2021, Liberty acquired PropX".
- **Fecha:** sin fecha en las páginas.
- **URL:** https://www.propx.com/services/logistics/ ; https://libertyenergy.com/completion-services/sand-and-logistics/
- **Qué demuestra** (autodeclarado):
  - PropConnect es un "transportation management system that effortlessly manages material loads from Terminal to wellhead, reducing time spent on logistics operations by up to 90%".
  - **App web:** configuración de trabajos (Box, Silo, Pile, transload), transportistas, tarifas y órdenes de compra; conciliación de cargas con OCR sobre tickets; reportes para analítica y facturación.
  - **App del chofer:** aceptar o rechazar cargas; geocercas para el check-in en terminal y pad.
- **Qué no demuestra:** optimización, API pública, uso en Argentina ni relación técnica con Sentinel.
- **Cómo afecta al diseño:** el TMS de última milla ya existe dentro del mismo grupo que Sentinel. FlowIQ no es un TMS.
- **Hipótesis que respalda:** H-A.
- **Riesgos:** pocos; es contexto competitivo de EE. UU.

## 7. SAP Transportation Management — documentación pública

- **Fuente:**
  - SAP Help Portal, "Freight Order (A2X)", API_FREIGHTORDER. Lectura completa en esta pasada.
  - SAP Learning, "Plan with the VSR Optimizer" y "Selection and Planning Profiles". Solo extracto del buscador.
- **Autor/org:** SAP.
- **Fecha:** la documentación de Help corresponde a la versión de S/4HANA Cloud 2608 (según la ruta del recurso). Las páginas de Learning no tienen fecha.
- **URL:**
  - https://help.sap.com/docs/SAP_S4HANA_CLOUD/588780cab2774a7ab9fffca3a7f919fe/4ca2bf7c61f541e290f948cfd9b785e5.html
  - https://learning.sap.com/courses/planning-and-execution-in-sap-s-4hana-transportation-management/plan-with-the-vsr-optimizer
  - https://learning.sap.com/courses/planning-and-execution-in-sap-s-4hana-transportation-management/selection-and-planning-profiles
- **Qué demuestra:**
  - **API_FREIGHTORDER (OData V4):**
    - Permite "create, update, and cancel freight orders", "Assign/Unassign freight units", "Report events" y "Calculate transportation charges".
    - Entidades: FreightOrder, FreightOrderItem (vehículo, producto), FreightOrderStop (ubicación, fechas y horas), FreightOrderStage (distancia, duración) y FreightOrderEvent ("actual arrival and actual departure of the vehicle at a certain stop").
    - Restricción: no debe usarse durante la planificación y subcontratación de órdenes creadas desde un TM externo bajo SAP_COM_0414.
    - Entre las operaciones de integración figuran "Send to Carrier" y "Subcontract".
  - **Optimizador VSR** (extracto):
    - Asigna unidades de flete a vehículos y define rutas y secuencias "such that all constraints are met and total costs are minimized".
    - Usa "evolutionary local search".
    - Penaliza la entrega temprana, tardía o no realizada.
    - Maneja ventanas horarias duras y blandas.
    - Las estrategias estándar son VSR_DEF y VSR_1STEP; incluye una "explanation tool".
- **Qué no demuestra:**
  - Qué operadoras de Vaca Muerta usan SAP TM y no solo MM/ERP.
  - Si los viajes de arena se registran como órdenes de flete.
  - Permisos de lectura, latencia o edición on-premise.
  - Si el VSR se usa al reprogramar fracturas.
- **Cómo afecta al diseño:**
  - Un adaptador de lectura podría tomar FreightOrderEvent (llegada y salida reales) como fuente de desvíos.
  - La duración de parada en SAP es un candidato natural de "supuesto corregible", equivalente al `unload_h` del laboratorio. **Es una hipótesis de mapeo sin validar.**
  - El VSR es un ejemplo del "optimizador existente" al que FlowIQ le entregaría un supuesto corregido (H-D), sin reemplazarlo.
- **Hipótesis que respalda:** H-A y H-D.
- **Riesgos:** no hay acceso a un SAP real para el hackathon. No hay que mostrar ni afirmar una integración con SAP.

## 8. nonlinear (Nonlinear Tecnología) — consultora argentina

- **Fuente** (ambas leídas completas en esta pasada; el PDF con `pdftotext`):
  - Blog "Planificación del abastecimiento de arena en pozos no convencionales".
  - Paper "Optimización y evaluación de factibilidad de cronogramas de operaciones no convencionales" (CONEXPLO 2026, Mendoza).
- **Autor/org:** nonlinear. El paper es de Franco Espinaco, Agustín Montagna y Alejandro Stablum.
- **Fecha:** el blog es del 17 sep 2026; el PDF está subido en `2026/10`.
- **URL:**
  - https://nonlinear.com.ar/planificacion-del-abastecimiento-de-arena-en-pozos-no-convencionales/
  - https://nonlinear.com.ar/wp-content/uploads/2026/10/Conexplo_Sch.pdf
- **Qué demuestra:**
  - **Cronograma:** el modelo de cronograma "se escribió en el lenguaje de programación ofrecido por la librería OR-Tools de Google". La robustez se evalúa con simulación de eventos discretos en "Simpy", con distribuciones "calibradas a partir de información histórica de operaciones reales".
  - **Re-simulación con datos reales:** "la metodología descrita permite fijar ejecuciones, por lo cual se brinda la posibilidad de avanzar el horizonte con los acontecimientos reales, evaluando la factibilidad del período remanente mediante nuevas corridas".
  - **Diagnóstico del problema:** habla de una "escisión conceptual entre las distintas jerarquías de decisión".
  - **Arena:**
    - Asignación de origen a destino, con malla y medio de transporte, que minimiza el costo total.
    - Simulación que "replica decisiones similares a las de un despachador real": enviar o demorar, redirigir, reforzar una ruta y cuántos camiones "on-call" hacen falta.
    - Resultados en forma de probabilidad de que un set quede en stand-by.
    - Órdenes de magnitud: 240 t por etapa, más de 100 camiones por día por pad y 30 t por camión.
- **Qué no demuestra:**
  - Que el servicio funcione en tiempo real.
  - Que capture decisiones o resultados reales y aprenda de ellos.
  - Clientes y datos publicados: los resultados son escenarios.
  - Integración con un TMS.
- **Cómo afecta al diseño:**
  - La misma pila del laboratorio (OR-Tools + SimPy) ya se ofrece como servicio local. El comparador convencional del laboratorio no es un hombre de paja.
  - FlowIQ puede complementar este tipo de modelos: propone qué distribución o parámetro recalibrar a partir de las excepciones y lo prueba re-ejecutando el mismo modelo.
- **Hipótesis que respalda:** H-A y H-D.
- **Riesgos:** presentar "OR-Tools + SimPy" como innovación. El jurado de SPE Patagonia puede conocer a nonlinear.

## 9. OREDA y Catena-X — gobernanza (no implementar un consorcio)

- **Fuente:**
  - OREDA: home. Lectura completa.
  - Catena-X: "About us" (lectura completa), "Data Exchange Governance" v1.0 (extracto del PDF) y Eclipse Tractus-X "Connector KIT – Adoption View" y "Policies in Catena-X" (extractos).
- **Autor/org:**
  - OREDA: "not-for-profit UK Company Limited by Guarantee", con directores de las empresas miembro.
  - Catena-X: Catena-X Automotive Network e.V. (Berlín) y el proyecto Eclipse Tractus-X.
- **Fecha:**
  - OREDA: la página no tiene fecha; declara "since 1981".
  - Data Exchange Governance: 7 jun 2024, v1.0.
- **URL:**
  - https://www.oreda.com/
  - https://catena-x.net/about-us/
  - https://protected-files.catena-x.net/240607_Catena-X_Data_Exchange_Governance_v1.0.pdf
  - https://eclipse-tractusx.github.io/docs-kits/kits/connector-kit/adoption-view/
  - https://github.com/eclipse-tractusx/eclipse-tractusx.github.io/blob/main/docs-kits/kits/connector-kit/adoption-view/policies-in-catena.md
- **Qué demuestra:**
  - **OREDA:**
    - Es una base de datos de confiabilidad que aportan los miembros: 21.000 equipos topside, 47.000 registros de falla y 87.000 de mantenimiento.
    - Contribuyó a ISO 14224, ISO 20815 e ISO/TR 12489.
    - El acceso tiene niveles: "members, associate members, and non-members" con "different levels of filtering capabilities".
    - Los miembros influyen sobre "data scope and methodology".
  - **Catena-X:**
    - Promete intercambio "sovereign, standardized, and secure", donde "All participants retain full control over their data".
    - Su gobernanza separa estándares, código abierto (Tractus-X) y operadores (p. ej. Cofinity-X).
    - **Data Exchange Governance v1.0:**
      - Se intercambia mediante un "Registered Connector" y para "Predefined Purposes".
      - Hay "Access Policies" para restringir quién accede, mencionando el cumplimiento antimonopolio.
      - "Participants may only exchange data within an existing customer or supplier relationship (one-up/one down), unless specified otherwise".
    - **Tractus-X:** cada política de uso combina FrameworkAgreement y UsagePurpose. El participante acredita su compromiso con una `DataExchangeGovernanceCredential`.
- **Qué no demuestra:**
  - Que el modelo sirva para logística de oil & gas en Argentina.
  - Que las operadoras quieran compartir datos.
  - Validez frente a la Ley 27.442 de Defensa de la Competencia: no se analizó jurídicamente.
- **Cómo afecta al diseño:** FlowIQ toma solo patrones, sin implementar un consorcio:
  1. un vocabulario fijo para los campos de una experiencia, en la línea de ISO 14224;
  2. una política de uso por objeto compartido, con propósito y relación declarada;
  3. campos bloqueados: precio, identificadores y datos personales;
  4. exportación portátil.
  - En el laboratorio ya funciona el bloqueo de `price` y la denegación de acceso a memoria privada.
- **Hipótesis que respalda:** H-F.
- **Riesgos:**
  - Compartir precios o capacidad entre operadoras competidoras tiene un riesgo legal.
  - Un consorcio lleva años; vender una "red de operadoras" en una demo de 2 minutos no es creíble.
  - En el laboratorio el beneficio de compartir fue casi nulo (ficha 20).

## 10. Process Mining Manifesto y OCEL 2.0

- **Fuente:**
  - "Process Mining Manifesto" (IEEE Task Force on Process Mining). Lectura completa del PDF alojado en tf-pm.org.
  - "OCEL (Object-Centric Event Log) 2.0 Specification", arXiv 2403.01975. Lectura completa.
- **Autor/org:**
  - Manifesto: IEEE Task Force on Process Mining, "more than 75 people involving more than 50 organizations".
  - OCEL 2.0: A. Berti, I. Koren, J. N. Adams, G. Park, B. Knopp, N. Graves, M. Rafiei, L. Liß, L. Tacke Genannt Unterberg, Y. Zhang, C. Schwanen, M. Pegoraro y W. M. P. van der Aalst (RWTH Aachen).
- **Fecha:**
  - Manifesto: publicado en "Business Process Management Workshops 2011, LNBIP Vol. 99, Springer".
  - OCEL 2.0: especificación versión 2.0 del 16 oct 2023; enviada a arXiv en marzo de 2024.
- **URL:**
  - https://www.tf-pm.org/resources/manifesto
  - https://www.tf-pm.org/upload/1580737631545.pdf
  - https://arxiv.org/abs/2403.01975
- **Qué demuestra:**
  - **Manifesto, principios relevantes:**
    - GP1, "Event Data Should Be Treated as First-Class Citizens": los eventos deben ser confiables, completos, con semántica definida y seguros en privacidad.
    - GP2, "Log Extraction Should Be Driven by Questions".
    - GP6: la minería de procesos es continua.
  - **Manifesto, desafíos relevantes:**
    - C7, "Cross-Organizational Mining".
    - C8, "Providing Operational Support", con tres actividades: detect, predict y recommend.
    - C9: combinar la minería de procesos con optimización y simulación.
  - **Manifesto, calidad de logs:** define niveles de madurez de ★ a ★★★★★.
  - **OCEL 2.0:**
    - Un evento puede referirse a "any number of objects of different types".
    - Representa cambios de atributos de los objetos en el tiempo y relaciones calificadas objeto-objeto y evento-objeto.
    - Tiene tres formatos (SQLite, XML y JSON) con esquemas de validación publicados.
- **Qué no demuestra:**
  - Que usar OCEL mejore la calidad de las decisiones.
  - Adopción en Vaca Muerta.
  - Rendimiento con volúmenes reales.
- **Cómo afecta al diseño:**
  - **Formato del log de FlowIQ:** OCEL 2.0 mínimo, exportable en JSON.
    - Objetos: set, pad, etapa, pedido, camión, rol de cuadrilla (no la persona), supuesto y decisión.
    - Eventos: cambio de programa, despacho, arribo, inicio y fin de descarga, decisión, corrección propuesta y aprobación o rechazo.
  - **Campos:** se extraen solo los necesarios para la pregunta de L17 (GP2).
  - **Calidad del log:** medirla y declararla en la demo (GP1).
- **Hipótesis que respalda:** H-B; H-F (C7).
- **Riesgos:** sobreingeniería en un hackathon. Mantener el esquema chico y validarlo con Pandera o con el JSON Schema oficial. `INDUSTRY_RESEARCH.md` citaba arXiv 2403.01982 ("OCEL 2.0 Resources"), que es un trabajo distinto: no confundirlos.

## 11. Aamodt & Plaza — Case-Based Reasoning

- **Fuente:** "Case-Based Reasoning: Foundational Issues, Methodological Variations, and System Approaches", AI Communications 7(1). Lectura del PDF de los autores. `doi.org` no respondió (timeout); los metadatos se tomaron de la página del editor que devolvió el buscador.
- **Autor/org:** Agnar Aamodt y Enric Plaza.
- **Fecha:** 1994.
- **URL:**
  - https://doi.org/10.3233/AIC-1994-7104
  - https://journals.sagepub.com/doi/10.3233/AIC-1994-7104
  - https://www.iiia.csic.es/~enric/papers/AICom.pdf
- **Qué demuestra:**
  - **El ciclo CBR:** "RETRIEVE the most similar case or cases; REUSE the information and knowledge in that case to solve the problem; REVISE the proposed solution; RETAIN the parts of this experience likely to be useful".
  - **Reuse:** puede copiar o adaptar, con reuso "transformational" o "derivational". El paso de adaptar tiene en cuenta "the differences among the past and the current case".
  - **Revise:** se prueba la solución, "e.g. by being applied to the real world environment or evaluated by a teacher", y se repara si falla.
- **Qué no demuestra:** eficacia en logística de fractura ni métricas de similitud adecuadas para este dominio. Es una síntesis conceptual de 1994.
- **Cómo afecta al diseño:**
  - FlowIQ es un ciclo CBR con dos condiciones explícitas:
    - **Revise** es el replay con el mismo optimizador más la aprobación humana.
    - **Retain** solo guarda la experiencia después de observar el resultado.
  - El filtro de aplicabilidad vive entre Retrieve y Reuse: compara las diferencias y rechaza si no aplica.
  - El laboratorio V1 mostró el costo de no hacerlo: la recuperación sin filtro (D) eligió `none` en 30 de 30 escenarios.
- **Hipótesis que respalda:** H-C y H-D.
- **Riesgos:**
  - **Arranque en frío:** con 10 experiencias el laboratorio V1 quedó peor que el horizonte móvil.
  - Las métricas de similitud son frágiles.

## 12. KCS (Knowledge-Centered Service) v6

- **Fuente:** KCS v6 Practices Guide: secciones "The Solve Loop", "The Evolve Loop" y "The Double Loop Process". Extractos del buscador del sitio oficial.
- **Autor/org:** Consortium for Service Innovation.
- **Fecha:** "v6 released 21 April 2016".
- **URL:**
  - https://library.serviceinnovation.org/KCS/KCS_v6/KCS_v6_Practices_Guide
  - https://library.serviceinnovation.org/KCS/KCS_v6/KCS_v6_Practices_Guide/030/030
  - https://library.serviceinnovation.org/KCS/KCS_v6/KCS_v6_Practices_Guide/030/040
- **Qué demuestra:** el método propuesto, basado en la experiencia de los miembros del consorcio.
  - **Solve Loop:** Capture ("capture in the workflow"), Structure, Reuse ("Search early, search often") e Improve ("reuse is review", "flag it or fix it").
  - **Evolve Loop:** analiza el conjunto de eventos del Solve Loop y hace análisis de causa raíz para mejorar procesos y productos.
  - **Cuánta estructura:** "A little bit of structure… helps enormously, while too much structure is disruptive."
- **Qué no demuestra:** eficacia medida en este contexto (la guía es de prácticas, no un estudio) ni su aplicación a operaciones de campo de oil & gas.
- **Cómo afecta al diseño:**
  - Capturar la decisión dentro del flujo del despachante, sin un formulario aparte, con una plantilla mínima.
  - Cada reutilización deja una marca de "aplicó / no aplicó / por qué": reutilizar es revisar.
  - El Evolve Loop equivale a la propuesta de corrección de un supuesto a partir del conjunto de desvíos, que es el mecanismo de V2.
- **Hipótesis que respalda:** H-B y H-C.
- **Riesgos:** carga de adopción en campo. La idea de "subproducto del trabajo" también la usa Seeq, así que no diferencia.

## 13. Pillac et al. — Dynamic Vehicle Routing Problems

- **Fuente:** "A review of dynamic vehicle routing problems", European Journal of Operational Research 225(1):1–11. Lectura del texto completo (copia académica) y de los metadatos en RePEc y OpenAlex.
- **Autor/org:** Victor Pillac, Michel Gendreau, Christelle Guéret y Andrés L. Medaglia.
- **Fecha:** 2013; disponible online desde el 30 ago 2012.
- **URL:** https://doi.org/10.1016/j.ejor.2012.08.015
- **Qué demuestra:**
  - **Clasificación:** ordena los problemas de ruteo por "evolution and quality of information" (estático o dinámico; determinístico o estocástico) e introduce el "degree of dynamism".
  - **Métodos:** en el caso dinámico y determinístico distingue "periodic reoptimization", que resuelve el estado actual en "decision epochs", y "continuous reoptimization", que mantiene una memoria adaptativa de buenas soluciones.
- **Qué no demuestra:** nada específico de arena ni de fractura; es una revisión metodológica.
- **Cómo afecta al diseño:**
  - L17 es dinámico y estocástico: cambia el programa del set y los tiempos de descarga son inciertos.
  - El horizonte móvil del laboratorio es una "periodic reoptimization" estándar y es un comparador legítimo.
  - FlowIQ no propone un algoritmo nuevo de ruteo dinámico. Trabaja sobre la calidad de la información que recibe el optimizador.
- **Hipótesis que respalda:** H-A y H-D.
- **Riesgos:** presentar la replanificación como novedad.

## 14. Sargent — Verificación y validación de modelos de simulación

- **Fuente:** "Verification and validation of simulation models", Journal of Simulation 7(1):12–24. Lectura completa (copia académica) y metadatos en Taylor & Francis y RePEc.
- **Autor/org:** R. G. Sargent (Syracuse University).
- **Fecha:** 2013; publicado online el 7 dic 2012.
- **URL:** https://doi.org/10.1057/jos.2012.20
- **Qué demuestra:**
  - **Verificación:** "ensuring that the computer program of the computerized model and its implementation are correct".
  - **Validación:** "substantiation that a model within its domain of applicability possesses a satisfactory range of accuracy consistent with the intended application".
  - **Alcance de la validez:** depende del propósito y de las condiciones experimentales.
  - **Momento de fijar la precisión:** la precisión aceptable se define "prior to starting the development of the model or very early".
  - **Dimensiones de validez:** conceptual, verificación, operacional y de datos.
- **Qué no demuestra:** que el simulador de FlowIQ sea válido.
- **Cómo afecta al diseño:**
  - Hay que separar en la comunicación tres estados distintos:
    - **Verificado:** el laboratorio tiene tests de masa, capacidad y seguridad.
    - **Protocolo congelado antes de evaluar:** hecho en V2.
    - **Validación operacional con datos de campo:** no hecha.
  - La validez de los datos está cubierta solo en parte, con la calibración del Adjunto IV (232 t por etapa).
- **Hipótesis que respalda:** H-D.
- **Riesgos:** decir en la demo "validado" cuando solo está verificado en laboratorio.

## 15. Nature Human Behaviour — meta-análisis de combinaciones humano-IA

- **Fuente:** "When combinations of humans and AI are useful: A systematic review and meta-analysis". Lectura completa.
- **Autor/org:** Michelle Vaccaro, Abdullah Almaatouq y Thomas Malone (MIT).
- **Fecha:** publicado el 28 oct 2024.
- **URL:** https://doi.org/10.1038/s41562-024-02024-1
- **Qué demuestra:**
  - **Datos:** meta-análisis preregistrado de 106 experimentos y 370 tamaños de efecto, con estudios publicados entre 2020 y mediados de 2023.
  - **Efectos principales:**
    - Humano + IA frente al mejor de los dos por separado: g = −0,23 (IC95% −0,39 a −0,07).
    - Humano + IA frente al humano solo: g = 0,64.
  - **Por tipo de tarea:**
    - Tareas de **decisión**: g = −0,27 (significativo).
    - Tareas de creación: g = 0,19 (no significativo).
  - **Según quién rinde mejor solo:**
    - Si el humano rinde más que la IA: g = 0,46.
    - Si la IA rinde más: g = −0,54.
  - **Explicaciones y confianza:** "neither of these factors significantly affected the performance".
  - **Contexto:** en más del 95% de los sistemas analizados decide el humano.
  - **Heterogeneidad:** muy alta (I² = 97,7%).
- **Qué no demuestra:** nada sobre despacho de oil & gas ni sobre contextos de campo; son sobre todo experimentos controlados. Los autores advierten posible sesgo de publicación.
- **Cómo afecta al diseño:**
  - L17 es una tarea de decisión, que es justamente donde el meta-análisis encuentra pérdidas. No se puede asumir que "copiloto + despachante" mejore.
  - Las explicaciones solas no garantizan mejora.
  - FlowIQ debe abstenerse cuando la experiencia no aplica y aportar donde el humano tiene ventaja de información (contexto de campo).
  - Una evaluación seria necesita tres condiciones: humano solo, sistema solo y humano + sistema.
- **Hipótesis que respalda:** H-E. Contradice la idea de que el asistente siempre ayuda.
- **Riesgos:** si las propuestas de FlowIQ son peores que el juicio del despachante, combinarlas puede empeorar el resultado. Esto no se midió.

## 16. Generative AI at Work — no extrapolar a petróleo

- **Fuente:** "Generative AI at Work", The Quarterly Journal of Economics 140(2):889–942. Lectura del texto en Oxford Academic.
- **Autor/org:** Erik Brynjolfsson, Danielle Li y Lindsey Raymond.
- **Fecha:** mayo de 2025; publicado online el 4 feb 2025. El working paper NBER w31161 es de 2023 y reportaba 14%.
- **URL:** https://doi.org/10.1093/qje/qjae044
- **Qué demuestra:**
  - **Muestra:** 5.172 agentes de soporte al cliente por chat de una empresa de software para pymes de EE. UU., la mayoría en Filipinas.
  - **Efecto promedio:** +15% en "issues resolved per hour".
  - **Por experiencia:** los agentes menos experimentados mejoran en velocidad y calidad, con cerca de +30% en resoluciones por hora. Los más experimentados ven "small gains in speed and small declines in quality".
  - **Dónde ganan más:** las ganancias son mayores en "moderately rare problems".
- **Qué no demuestra:** nada sobre petróleo, logística física, despacho ni operaciones de campo. **No se extrapola ningún porcentaje a Vaca Muerta.**
- **Cómo afecta al diseño:** solo como analogía de un mecanismo plausible.
  - Transferir lo que hacen los expertos a quienes recién empiezan podría importar en rotaciones de despachantes. Es una hipótesis a probar, no un beneficio esperado.
  - Si el valor se concentra en problemas "moderadamente raros", FlowIQ debería apuntar a excepciones poco frecuentes que tengan algo de historia.
- **Hipótesis que respalda:** H-B (débilmente, como plausibilidad) y H-E.
- **Riesgos:** citar "+14%" o "+15%" como ganancia esperada sería un error de transferencia.

## 17. GOTECH 2025 — APU "Crude Intelligence"

- **Fuente:** noticia institucional de APU. **apiit.my/news no estuvo accesible el 2026-12-06:** el artículo devolvió HTTP 500 o timeout, y `http://www.apiit.my/news` devolvió 404. El mismo artículo se leyó en `apu.edu.my/news`. El buscador mostró además `apiit.my/268-awards-2025`, que lista "AI Hackathon II (GOTECH) | 1st Place Winner" (extracto).
- **Autor/org:** Asia Pacific University of Technology & Innovation (APU / APIIT), Malasia.
- **Fecha:** 14 may 2025. El evento fue del 21 al 23 abr 2025.
- **URL:**
  - https://www.apiit.my/news/ai-mastery-fuels-apus-global-victory-gotech-2025 (no accesible)
  - https://www.apu.edu.my/news/ai-mastery-fuels-apus-global-victory-gotech-2025
  - http://www.apiit.my/268-awards-2025 (extracto)
- **Qué demuestra** (solo lo que dice la noticia):
  - **Resultado:** el equipo "Crude Intelligence" ganó el primer puesto en el "AI Hackathon II", parte de GOTECH 2025, en el Dubai World Trade Centre.
  - **Equipo:** Hazem Saeed Ali Hasyan y Muhammad Noman Kayani, con el mentor Muhammad Syahmi Afif bin Mokhtar Yazid.
  - **Proyecto:** "AI Surface Network Production Flow Behaviour Prediction and Optimisation", que usa "machine learning models to predict oil, gas, and water production based on historical surface network data".
  - **Organización:** GOTECH lo organizó Dragon Oil junto con SPE International.
  - **Participación:** la noticia dice "122 international participants from 20 countries"; el boletín PDF de APU (Engineers Insight Vol. 34) dice "122 submissions from more than 20 countries". **Las cifras no coinciden.**
- **Qué no demuestra:** criterios del jurado, métricas del modelo, datos usados, método ni por qué ganó.
- **Cómo afecta al diseño:** referencia débil. El proyecto ganador se describe como un problema acotado, con datos históricos y un resultado concreto. No se infiere nada más.
- **Hipótesis que respalda:** H-G (débil).
- **Riesgos:** sobreinterpretar una nota institucional autopromocional.

## 18. NASA Space Apps — Judging & Awards Guide (referencia de presentación)

- **Fuente:** "Judging & Awards Guide". Extracto amplio del buscador.
- **Autor/org:** NASA International Space Apps Challenge.
- **Fecha:** la página muestra el 13 nov 2026.
- **URL:** https://www.spaceappschallenge.org/resources/judging-awards-guide/
- **Qué demuestra:**
  - **Criterios:** cinco, puntuados de 1 a 5: Impact, Creativity, Validity, Relevance y Presentation.
  - **Presentation:** "clearly conveying the challenge, their proposed solution, and its significance", con un relato "engaging and well-structured".
  - **Demo para el jurado global:** límite de 7 diapositivas o video de 30 segundos.
- **Qué no demuestra:** **no son los criterios oficiales de Vaca Muerta Build.** Los criterios de VMB son los de la ficha 1, y allí "Solución y demo" es lo que más pesa.
- **Cómo afecta al diseño:** sirve como lista de control para estructurar los 2 minutos:
  1. problema de L17 en una frase;
  2. un caso que funciona en vivo;
  3. resultado y límite;
  4. qué haría falta para un piloto.
- **Hipótesis que respalda:** H-G.
- **Riesgos:** optimizar el relato por encima de que funcione; en VMB pesa más la demo.

## 19. Librerías — adecuación a ARM64 y al hackathon

- **Fuente:**
  - API JSON de PyPI, consultada el 2026-12-06.
  - Verificación local en `.venv` del repo (arm64, Python 3.13.13).
- **Autor/org:**
  - OR-Tools: Google.
  - HiGHS: equipo HiGHS.
  - SimPy: Team SimPy.
  - scikit-learn: comunidad scikit-learn.
  - FastAPI: Sebastián Ramírez y comunidad.
  - Pandera: Union.ai y comunidad.
- **Fecha:** fechas de subida de la última versión, en la tabla.
- **URL:**
  - https://pypi.org/project/ortools/
  - https://pypi.org/project/highspy/
  - https://pypi.org/project/simpy/
  - https://pypi.org/project/scikit-learn/
  - https://pypi.org/project/fastapi/
  - https://pypi.org/project/pandera/
- **Qué demuestra:**

  | Paquete | Última versión (subida) | Licencia | Python | Ruedas macOS arm64 | En `.venv` local |
  |---|---|---|---|---|---|
  | ortools | 9.15.6755 (2026-01-14) | Apache 2.0 | ≥3.9 | cp39–cp314; también Linux aarch64 | Sí, 9.15.6755 |
  | highspy | 1.16.1 (2026-12-02) | MIT | ≥3.9 | cp39–cp315; también aarch64 | No |
  | simpy | 4.1.2 (2026-05-24) | MIT | ≥3.8 | Python puro | Sí, 4.1.2 |
  | scikit-learn | 1.9.1 (2026-09-10) | BSD-3-Clause | ≥3.11 | cp311–cp315 | No |
  | fastapi | 0.165.2 (2026-12-05) | MIT | ≥3.11 | Python puro | Sí, pero no está declarado en `pyproject.toml` |
  | pandera | 0.36.0 (2026-11-10) | MIT | ≥3.10 | Python puro | Sí, pero no está declarado en `pyproject.toml` |

- **Qué no demuestra:**
  - Rendimiento en los modelos de FlowIQ.
  - Qué solvers trae empaquetados la rueda de OR-Tools: no se verificó.
  - Compatibilidad futura de FastAPI 0.165.2, publicada el día anterior a esta consulta.
- **Cómo afecta al diseño:**
  - **La pila alcanza en Apple Silicon sin compilar:** OR-Tools para el planificador, SimPy para el replay, pandas, FastAPI para una API de solo lectura y Pandera para validar entradas y log.
  - **Opcionales:** HiGHS solo si hace falta un LP/MIP fuera de OR-Tools; scikit-learn solo para el comparador de recalibración estadística.
  - **Antes del evento:**
    - fijar versiones con `uv lock`;
    - declarar FastAPI y Pandera en `pyproject.toml`;
    - pre-descargar ruedas, porque la conectividad en la sede es desconocida.
- **Hipótesis que respalda:** H-D (poder re-ejecutar el mismo optimizador de forma reproducible).
- **Riesgos:**
  - Actualizar a último momento, en especial FastAPI.
  - Tener dependencias instaladas que no están declaradas.

## 20. Hallazgos propios del laboratorio local (V1 y V2)

- **Fuente:**
  - `RESULTS.md`, `RESULTS_V2.md`, `GO_NO_GO_V2.md` y `EXPERIMENT_PROTOCOL_V2.md`.
  - `results/v1/verdict_partial.json`, `results/v2/verdict_v2.json` y `results/v2/summary_eval.csv`.
- **Autor/org:** equipo FlowIQ; laboratorio propio y sintético.
- **Fecha:** 2026-12-06. Commits `66564c9` (etapa 1) y `c0ffbd7` (etapa 2).
- **URL:** archivos locales de este repo.
- **Qué demuestra:**
  - **V1 midió políticas, no la hipótesis de producto:**
    - Comparó la elección entre `none`, `rules` y `rolling` en 30 escenarios de evaluación.
    - Costo mediano: E 1.072.326 frente a C (horizonte móvil) 1.074.008, es decir ≈0%. Bootstrap 95% de la diferencia: [−143k, +2k]. No cumple el criterio de −5%.
    - D (experiencia más parecida, sin filtro) eligió `none` en 30 de 30 escenarios.
    - Con 10 experiencias en memoria, E quedó peor que C.
    - La experiencia externa aportó 0.
  - **V2 midió supuestos (`unload_h`):**
    - 24 escenarios, de los cuales 12 son de evaluación ciega. El protocolo se congeló antes de evaluar y la referencia (C) se eligió en el conjunto de desarrollo.
    - **E ≈ C económicamente.** La diferencia mediana es 0. La media es −1.476 USD (bootstrap [−3.784; −97]) sobre un costo mediano de ~1,475 M, es decir ~0,1%, lejos del umbral de −5%.
    - **El filtro baja los falsos positivos frente a D:** E tuvo 0% y D 33%; en la familia "modelo adecuado", D modificó el supuesto en el 100% de los casos.
    - D fue +0,88% más caro en mediana.
    - **Detección:** en "supuesto incorrecto", C detectó 4 de 4 y E 1 de 4. Tasa global de detección correcta: C 1,00 y E 0,75.
    - **Colaboración:** la experiencia externa relevante cambió unos 116 USD, una diferencia irrelevante. La incompatible se rechazó. El aislamiento de memoria privada y el bloqueo de `price` funcionaron.
- **Qué no demuestra:**
  - Validez de campo.
  - Reducción del esfuerzo humano: no se midió.
  - Superioridad frente al diagnóstico convencional.
  - Poder estadístico: 12 escenarios de evaluación es poco.
  - Además, un único parámetro escalar no representa bien la congestión ni las ventanas de cuadrilla. Los costos son hipotéticos.
- **Cómo afecta al diseño:**
  - **Lo único que se puede afirmar:** "una capa de aplicabilidad evita recomendaciones espurias de memoria (0% frente a 33% de falsos positivos) sin empeorar el costo frente a un diagnóstico convencional, probado con el mismo planificador".
  - **Lo que no se puede afirmar:** que FlowIQ detecta mejor que C ni que ahorra 5%.
  - **Próximo paso:** modelos de causa que no sean escalares (turno, congestión) y una prueba con personas que mida tiempo de investigación y las tres condiciones de la ficha 15.
- **Hipótesis que respalda:**
  - H-C: respaldada en laboratorio.
  - H-D: el método está implementado.
  - H-B en su vía económica: **no respaldada**.
  - H-F: el beneficio de compartir no está demostrado.
- **Riesgos:**
  - Vender V1 o V2 como resultados de campo.
  - Ocultar que C detectó mejor que E: el jurado puede preguntarlo.
  - Usar código previo si el reglamento no lo permite (ficha 1).

---

## Síntesis para el diseño V3

1. **No competir en las capas cubiertas.** Inventario en tiempo real, pronóstico de 24 h, redespacho, TMS, FSM y copiloto conversacional ya los documentan públicamente Liberty, PropX, Avancargo, Seeq y Cognite (ver la matriz).
2. **Diferencial defendible y acotado.** FlowIQ propone qué supuesto del planificador está mal después de un cambio de programa del set. Lo prueba re-ejecutando el mismo planificador con los mismos shocks y se abstiene cuando la experiencia no aplica. No se encontró documentación pública de que un competidor haga explícitamente la prueba de antes y después con el mismo optimizador (`not_public`, que no prueba ausencia).
3. **No es una tesis nueva en abstracto.** Capturar decisiones como subproducto del trabajo ya es la propuesta de Seeq y Cognite. Decirlo así ante el criterio de novedad.
4. **Evidencia honesta.** En laboratorio, E ≈ C en costo y E < C en detección; el filtro reduce falsos positivos frente a D. Nada está validado en campo.
5. **Arquitectura.** Solo lectura sobre exportaciones (CSV, OData de SAP o API de un proveedor, a confirmar). Log en OCEL 2.0 mínimo. Herramientas deterministas para el cálculo y decisión humana final.
6. **Pendientes de confirmar antes del 9 de diciembre:**
   - regla sobre desarrollo previo;
   - datos que provee la organización;
   - quién integra la mesa de Logística;
   - qué es VeLO.
