# FlowIQ — L17 (investigación)

Capa de inteligencia operativa colectiva para logística de arena en fractura (Vaca Muerta Build 2026).

**Dictamen:** GO CONDICIONAL — `GO_NO_GO_FINAL.md`

## Qué es

No es un TMS. Integra datos → detecta desviaciones → incorpora criterio humano → evalúa con el **mismo** optimizador OR-Tools → persiste experiencias aplicables.

## Arranque

Ver `RUN_LOCAL.md`.

```bash
PYTHONPATH=. .venv/bin/uvicorn api.main:app --host 127.0.0.1 --port 8000
cd web && pnpm install && pnpm dev
```

**Agente conversacional:** `POST /api/agent/turn` · health `GET /api/agent/health`  
**Engineering Engine:** `GET /api/engine/capabilities` · `POST /api/engine/compile` · `POST /api/engine/evaluate`  
Sin `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` el chat/agente responden **ERROR** (sin fallback).  
Auditorías: `FLOWIQ_CONVERSATIONAL_AGENT_MASTER_AUDIT.md` · `FLOWIQ_FINAL_MASTER_AUDIT.md`  
Evidencia: `results/conversational_agent/` · `results/final_master/` · `results/acceptance/`.

## Evidencia

| Doc | Contenido |
|---|---|
| `FLOWIQ_CONVERSATIONAL_AGENT_MASTER_AUDIT.md` | Auditoría integral del agente |
| `FINAL_AUDIT.md` | Matriz de auditoría |
| `ECONOMIC_UNIT_VALIDATION.md` | Unidades de costo |
| `TEMPORAL_REPLAY_VALIDATION.md` | Replay prospectivo |
| `FAILURE_ANALYSIS.md` | E vs C y held-out |
| `RESULTS_FINAL.md` | Resultados |
| `ACCEPTANCE_REPORT.md` | Cierre MVP PASS/FAIL |
| `GO_NO_GO_FINAL.md` | Dictamen |
| `HACKATHON_DEMO_2MIN.md` | Guion 2+2 |
| `ARCHITECTURE_DECISIONS.md` | Decisiones |
| `ESTADO_COMPLETO_FLOWIQ_V3.md` | Inventario extendido |

## Datos

- Adjunto IV: `data/raw/adjunto_iv.csv` (REAL_PUBLIC)
- Calibración: `data/calibration/vm_distributions_v3.json` (DERIVED)
- Logística de demo: SIMULATED
- Costos: ASSUMPTION

## Seguridad

No hay API keys en el repo. `.env.example` documenta variables opcionales de servidor. El navegador no recibe secretos.

## Tests

```bash
PYTHONPATH=. .venv/bin/python -m pytest -q
cd web && pnpm exec playwright test   # API+UI levantados
```

## Ramas locales de investigación

- `research-l17` — etapa 1
- `research-l17-etapa2` — etapa 2
- `research-l17-v3` — MVP V3
- `research-l17-conversational-agent` — agente controlado
- `research-l17-final-engine` — Engineering Engine tipado
- `research-l17-acceptance` — aceptación integral (rama activa de cierre)
