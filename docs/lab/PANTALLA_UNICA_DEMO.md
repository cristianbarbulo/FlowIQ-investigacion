# FlowIQ — Guía didáctica de la pantalla única

Documento único para el hackathon: qué ves, cómo funciona, qué entra, qué queda afuera, y por qué debe presentarse así.

---

## 1. Respuesta directa

**Sí: esta es la única pantalla de producto.**

- En el frontend Next.js hay **una sola ruta**: `/` → `web/app/page.tsx` → `Dashboard`.
- No hay login, settings, multi-página, ni dashboard secundario.
- Los tres botones **A · Mejora / B · Incompatible / C · Sin mejora** no son “otras pantallas”: son **tres escenarios de demostración** dentro de la misma composición.

Eso es deliberado: FlowIQ se presenta como un **ciclo operativo completo visible de un vistazo**, no como un suite de módulos.

---

## 2. Qué es esta pantalla (en una frase)

Es el **panel de decisión** de una organización experimental: muestra de dónde salen los datos, qué desviación se observó, qué hipótesis plantea el sistema, cómo distintos criterios humanos reaccionan, qué pasa si se evalúa el cambio con el **mismo** OR-Tools, y qué dice la investigación — todo con etiquetas de evidencia (REAL_PUBLIC / DERIVED / SIMULATED / ASSUMPTION).

---

## 3. Recorrido visual de arriba hacia abajo

### 3.1 Cabecera (Header)

| Elemento | Qué significa | Cómo usarlo en demo |
|---|---|---|
| **FlowIQ L17** | Identidad del producto / challenge | “No somos un TMS; somos la capa de conocimiento sobre el planificador.” |
| **Org Experimental A** | Multi-organización simulada; no es un cliente real | Deja claro que es laboratorio |
| **LAB** | Entorno de laboratorio | Honestidad ante el jurado |
| **GO CONDICIONAL · costos ASSUMPTION** | Dictamen científico + aviso de tarifas hipotéticas | Evita que lean “ahorro garantizado” |
| **A / B / C** | Tres casos etiquetados del protocolo | Cambiá de caso sin salir de la pantalla |
| **Motor v3-final · OR-Tools · sin LLM** | Salud del backend + modo asistente | Mostrá que el motor está vivo y que el chat no inventa con LLM |
| **Reiniciar demo** | Recarga datos frescos del API | Si algo quedó a medias en una corrida |

**Por qué va arriba:** el jurado entiende en 3 segundos *quiénes somos, en qué modo estamos y qué caso miramos*.

---

### 3.2 Franja de KPIs (KpiStrip)

Cinco chips. Son el “veredicto rápido” del escenario activo.

1. **Desviación observada** (ej. 33,1%)  
   Diferencia entre lo que el modelo operativo *cree* (unload 0,5 h) y lo que se *observa* en descargas. Etiqueta **DERIVED**.

2. **Eventos de descarga** (ej. 74 hasta t diagnóstico)  
   Cuánta evidencia temporal hay. Etiqueta **SIMULATED** (TMS/eventos de lab, no Avancargo comercial).

3. **Calidad de evidencia** (ej. 8,67/10)  
   Score explicable de cantidad/consistencia de señales. **No es probabilidad**.

4. **Beneficio neto** (ej. USD −2.000)  
   Resultado económico del cambio propuesto bajo **replay prospectivo** y tarifas **ASSUMPTION**.  
   Si es ≤ 0 con un “candidato”, el mensaje correcto es: *hubo hipótesis, pero no hay mejora justificable al momento del diagnóstico*.

5. **Optimizador** (OPTIMAL · 72/72)  
   El mismo CP-SAT corrió; no es un número inventado por un LLM.

**Didáctica:** los KPIs responden “¿hay señal?”, “¿con qué datos?”, “¿vale la pena el cambio?” sin scrollear.

---

### 3.3 Columna izquierda — Fuentes y contexto (SourcesPanel)

**Pregunta que responde:** *¿en qué nos basamos?*

- Lista de **fuentes conectadas** con:
  - nombre,
  - estado,
  - cantidad de registros,
  - **clasificación de evidencia** (REAL_PUBLIC, DERIVED, SIMULATED, ASSUMPTION),
  - nota / procedencia (hash, path, mock TMS…).
- Bloque **Operación**: título del escenario, familia, horizonte, entregas, media observada, etc.
- **Evidencia (eventos de descarga)**: muestra de eventos; cuántos exceden el plan.

**Didáctica:** primero se muestra la *cadena de custodia de datos*, después la oportunidad. Eso es lo que diferencia investigación seria de un “AI demo” vacío.

---

### 3.4 Centro — Oportunidad de mejora del modelo (OpportunityPanel)

**Pregunta que responde:** *¿qué sospecha el sistema y qué haríamos con eso?*

Bloques, en orden:

1. **Badge de clasificación**  
   Ej. *Candidata — requiere validación humana*.  
   Hipótesis ≠ hecho aprobado.

2. **Métricas de oportunidad**  
   Desviación, incertidumbre, puntaje oportunidad, confianza.

3. **Gráfico “Descarga planificada vs observada”**  
   Barras = duración observada; línea = supuesto del modelo (0,5 h).  
   Es la prueba visual de la desviación.

4. **Hipótesis + Estado**  
   Qué mecanismo se sospecha (ej. efecto de turno/noche), validación, aplicabilidad, costo de implementar, info faltante.

5. **Experiencias previas**  
   Aplicables vs incompatibles/rechazadas (filtro de memoria colectiva).  
   Escenario B existe para mostrar rechazo por material/contexto incompatible.

6. **Cambio propuesto**  
   Inputs `unload_h` / `unload_night_h` + botón **Evaluar mejora**.  
   Dispara el **mismo OR-Tools** en replay **prospectivo** (desde t_diag), no un “what-if” cosmético.

7. **Tabla Antes / Después**  
   Costo prospectivo, etapas, idle, pendientes, inadmisibles, estado del solver.  
   Debajo: ahorro bruto, costo implementar, **beneficio neto**.

8. **Decisión humana**  
   Aprobar experimental / rechazar / pedir info / mantener modelo.  
   Es registro experimental: **no modifica producción industrial real**.

**Didáctica del ciclo:**  
Detectar → Hipotetizar → Filtrar experiencias → Proponer → Evaluar con el mismo solver → Decidir humano.

---

### 3.5 Columna derecha — Asistente y validación (AssistantPanel)

**Pregunta que responde:** *¿puedo interrogar la evidencia sin salir?*

- Chat **determinista · sin LLM** (en el MVP actual).
- Preguntas rápidas: oportunidad, fuentes, experiencias, economía, qué falta confirmar.
- También cubre observación estructurada y preview de sharing (sin publicar solo).

**Importante para el jurado:**  
el asistente **no calcula costos**. Lee el paquete del escenario / herramientas de lectura. Si hubiera LLM real, seguiría orquestando tools; el motor económico sigue siendo OR-Tools + verificador.

---

### 3.6 Banda inferior — Comparador de criterios y experiencias (CriteriaComparator)

**Pregunta que responde:** *¿dos (o más) criterios humanos sobre el mismo problema llegan a lo mismo?*

- Perfiles **SIMULADOS** (Continuidad, Costo, Conservador, Explorador): mismos datos, distintos umbrales/objetivos.
- Tabla de resultados con **costo prospectivo**, idle, pendientes, restricciones.
- Bloques 6–10: conocimiento nuevo, qué investigar, aplicabilidad, memoria colectiva (borrador).
- **Criterio humano abierto**: texto libre → interpretar → confirmar y evaluar (mapeo limitado a cambios soportados; si no se puede mapear, no inventa).

**Didáctica:** no rankeamos ingenieros; comparamos **estrategias**. Preferencias ≠ restricciones duras (inventario, masa, inadmisibles).

---

### 3.7 Pie — Resultados de investigación (ResearchStrip)

Colapsable. Contiene el dictamen de laboratorio del protocolo V3:

- FlowIQ vs referencia (C_events),
- falsos positivos,
- detección,
- **criterio económico 5%: no cumplido** (negativo preservado a propósito),
- llamadas al solver,
- calibración Adjunto IV.

**Didáctica:** la UI no esconde el resultado científico incómodo. Eso refuerza GO CONDICIONAL.

---

## 4. Los tres escenarios (misma pantalla, tres historias)

| ID | Título en UI | Qué demuestra |
|---|---|---|
| **A** | Candidato detectado (evaluar prospectivo) | Hay desviación y propuesta; la evaluación prospectiva puede dar **neto ≤ 0** → no afirmar ahorro |
| **B** | Experiencia incompatible | Memoria + filtro de aplicabilidad (rechazo por contexto/material) |
| **C** | Sin mejora | Abstención correcta: modelo adecuado / classification none |

Cambiar A→B→C es el guion de 2 minutos sin abrir otra URL.

---

## 5. ¿Está “absolutamente todo” lo que hicimos?

### 5.1 Sí está en la pantalla (producto demo)

- Fuentes + clasificaciones de evidencia  
- Contexto operativo del escenario  
- Desviación + gráfico  
- Hipótesis / candidato  
- Experiencias aplicables vs rechazadas  
- Evaluación con OR-Tools (prospectivo)  
- Decisión humana experimental  
- Asistente determinista  
- Comparador de criterios + criterio abierto  
- Resultados de investigación y dictamen (−5% no cumplido)  
- Estado del motor (sin LLM obligatorio)

### 5.2 Existe en el sistema pero **no tiene botón propio en la UI**

Estas piezas son parte del MVP y de la aceptación; se ejercitan por **API / scripts / demo técnica**, no como páginas extra:

| Capacidad | Dónde vive | Por qué no es otra pantalla |
|---|---|---|
| Ingesta TMS mock | `POST /api/tms/ingest` · se refleja en Fuentes (`n_records`) | Evita un wizard de integración; la fuente ya aparece en la columna izquierda |
| Memoria SQLite persistente | `GET/POST /api/memory` | El comparador muestra borradores de memoria colectiva; la persistencia se valida en aceptación (reinicio) |
| Held-out / failure analysis | `results/final/` · `/api/research/final` | Evidencia de laboratorio; el strip ya muestra el veredicto |
| Sensibilidad de tarifas | harness de aceptación | Argumento Q&A, no un módulo UI |
| Docs / ACCEPTANCE_REPORT | repo | Para jurado técnico / repo, no para navegar en la demo |

**Conclusión honesta:** la pantalla única concentra el **viaje de decisión**. No es un catálogo de todos los endpoints. Lo que queda fuera es *infra de prueba y memoria cruda*, no otra “app” paralela.

### 5.3 Qué **no** debe esperarse ver (y está bien)

- Login / roles reales  
- Conector comercial Avancargo  
- LLM real cableado (el badge dice “sin LLM”)  
- Promesa de ahorro industrial  
- Ranking de personas  
- Multi-página de configuración ERP

---

## 6. Flujo mental recomendado (2 minutos)

1. Cabecera: LAB + GO CONDICIONAL + sin LLM.  
2. Fuentes: Adjunto IV REAL_PUBLIC + TMS SIMULATED.  
3. KPI desviación + gráfico.  
4. Evaluar / leer neto prospectivo (si es −2.000, explicarlo).  
5. Comparador: dos criterios ≠ una verdad única.  
6. Escenario C: abstención.  
7. Pie: −5% no cumplido → dictamen condicional.

Ese recorrido **solo es posible** porque todo está en una composición.

---

## 7. Por qué debe quedar así (justificación de diseño)

1. **El producto es un ciclo, no un menú.**  
   Separar “fuentes”, “oportunidad”, “evaluación” y “memoria” en pantallas rompería la narrativa Datos→Desviación→Criterio→Mismo solver→Decisión.

2. **El hackathon se gana (o se pierde) en comprensión, no en clicks.**  
   El jurado tiene ~2 minutos. Una sola viewport con jerarquía clara > tour de 5 URLs.

3. **La honestidad científica necesita coexistir con la demo.**  
   Ver el neto negativo y el “5% no cumplido” en el mismo lienzo que el gráfico evita el “slide de marketing” vs “slide de ciencia”.

4. **A/B/C como tabs, no como apps.**  
   Tres historias contrastantes del mismo motor. Eso es más fuerte que tres productos.

5. **Sin LLM obligatorio.**  
   La pantalla funciona offline/local. Eso es requisito de robustez del propio brief.

6. **No ampliar alcance.**  
   Agregar pantallas ahora diluiría el MVP cerrado y contradiría el cierre de aceptación.

---

## 8. ¿Es lo mejor para presentar al hackathon?

**Sí — con esta condición: narrar con honestidad.**

### A favor de pantalla única

- Cuenta la tesis completa sin perder al jurado.  
- Muestra evidencia, no solo UI bonita.  
- Permite contrastar A vs C en segundos.  
- Encaja el guion `HACKATHON_DEMO_2MIN.md`.  
- Deja visibles los negativos (neto ≤ 0, −5% no cumplido): eso suma credibilidad en un challenge de investigación.

### Lo que *no* conviene hacer

- Abrir docs Markdown durante la demo (salvo pregunta técnica).  
- Prometer el 4,36% retrospectivo.  
- Inventar que hay LLM si el badge dice lo contrario.  
- Navegar Postman delante del jurado (salvo Q&A de integración TMS).

### Forma óptima de presentar

1. Pantalla única en 1440×900 (o full screen).  
2. Guion 2+2.  
3. Repo + `ACCEPTANCE_REPORT.md` solo si preguntan evidencia.  
4. Una frase de cierre: *“El ciclo funciona; el ahorro no se afirma sin replay prospectivo ni tarifas reales.”*

---

## 9. Mapa mental (resumen)

```
[ Header: quién / modo / caso A·B·C / motor ]
[ KPIs: desviación · evidencia · neto · solver ]
[ Fuentes ] [ Oportunidad + eval + decisión ] [ Asistente ]
[ Comparador de criterios + criterio humano abierto ]
[ Resultados de investigación / GO CONDICIONAL ]
```

Una pantalla. Un ciclo. Tres historias. Sin páginas satélite.

---

## 10. Referencias rápidas

| Artefacto | Uso |
|---|---|
| Esta guía | Explicar la UI al equipo / jurado |
| `HACKATHON_DEMO_2MIN.md` | Cronómetro de demo + Q&A |
| `ACCEPTANCE_REPORT.md` | PASS/FAIL de cierre MVP |
| `GO_NO_GO_FINAL.md` | Dictamen |
| `RUN_LOCAL.md` | Cómo levantarla |

---

**Veredicto de presentación:** la pantalla única es la forma correcta y suficiente de mostrar FlowIQ en el hackathon. No hace falta otra pantalla de producto; hace falta un relato disciplinado sobre lo que ya está visible.
