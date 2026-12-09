# FlowIQ — Demo L17 (Vaca Muerta Build · jurado)

Capa de decisión para **cambio de programa** de un set de fractura.

- **5 casos concretos** en UI
- Cada click: **Adjunto IV + REFERENCE viaje → SimPy ×3 → OR-Tools CP-SAT en rama B**
- **A · histórico** vs **B · sistema** (B solo si mejora; si no, abstención)
- **Laura decide** — no despacha solo

No es un TMS. No usa Google Maps. Sin chat LLM en el camino crítico.

## Arranque

```bash
cd ~/Dev/Clientes/FlowIQ-investigacion
uv run uvicorn api.main:app --host 127.0.0.1 --port 8000
# otra terminal
cd web && pnpm install && pnpm dev
```

Abrir `http://127.0.0.1:3000`. Pitch: `HACKATHON_DEMO_2MIN.md`.

## Diagrama real de cada pasada

```text
Aviso (WA/planilla)
        │
        ▼
parse_program_change  ─── SIN LLM
        │
        ├─ REAL_PUBLIC→DERIVED: Adjunto IV p50 → sand_per_stage_t (~232 t)
        ├─ REFERENCE: Evento/Planeta Camión Entre Ríos 48→70/75 h
        │             (contexto “camiones en ruta”; no escala km lab)
        └─ SIMULATED: programa / flota / distancias lab / cuadrilla
           ASSUMPTION: USD/h (set parado CUESTA)
        │
        ▼
Disruption SimPy (SandLogisticsSimV2) ── misma física en 3 ramas
        │
        ├── Freeze (no actuar)     → costo peores
        ├── A histórico            → hold | rolling (sin CP-SAT)
        └── B sistema              → policy_ortools → OR-Tools CP-SAT
                                      (solver_calls, OPTIMAL en UI)
        │
        ▼
¿B mejora vs A y vs freeze?
   sí → mostrar B · recomendar B
   no → abstención (solver igual corrió)
        │
        ▼
Laura elige → avisos listos (no despacha)
```

API: `GET/POST /api/l17/demo` · `GET /api/l17/cases`

## Fuentes (honestidad)

| Qué | Clase | Rol en la pasada |
|-----|-------|------------------|
| Arena/etapa Adjunto IV | REAL_PUBLIC → DERIVED | Alimenta SimPy (`sand_per_stage_t`) |
| Viaje 48→70/75 h Entre Ríos | REFERENCE (débil) | Ventana / camiones en ruta |
| Programa, flota, km lab, cuadrilla | SIMULATED | Escenario demo |
| USD/h set/camión | ASSUMPTION | Costos A/B |

Detalle: `DATA_SOURCES.md` · límites: `LIMITATIONS_V3.md` · lab archivado: `docs/lab/`.

## Tests jurado

```bash
uv run pytest -q tests/test_l17_cases_engine.py tests/test_l17_demo.py tests/test_l17_battery.py
```

## Rama

`demo-l17-jury` — presentación hackathon. Investigación en ramas `research-l17-*` y `docs/lab/`.
