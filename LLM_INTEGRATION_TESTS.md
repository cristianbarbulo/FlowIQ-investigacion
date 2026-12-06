# LLM_INTEGRATION_TESTS

Fecha: 2026-12-06.

## Configuración

Variables **solo en servidor** (nunca en el navegador):

```bash
export OPENAI_API_KEY=sk-...          # preferido
# o
export ANTHROPIC_API_KEY=sk-ant-...
# opcional
export OPENAI_MODEL=gpt-4o-mini
export ANTHROPIC_MODEL=claude-sonnet-4-20250514
```

Reiniciar: `PYTHONPATH=. .venv/bin/uvicorn api.main:app --host 127.0.0.1 --port 8000`

## Endpoints

| Endpoint | Comportamiento |
|---|---|
| `POST /api/chat` | LLM si hay key; si no, fallback determinista (`llm_status=BLOCKED`) |
| `POST /api/chat/llm` | Fuerza LLM; `BLOCKED` sin credenciales |
| `POST /api/chat/tools` | Solo herramientas deterministas |

## Reglas verificadas en código

- Tools con allowlist; forbidden: sql/exec/shell/read_file/…
- Costos solo vía `evaluate_alternative` / motor OR-Tools
- `parse_human_strategy` → confirmación humana antes de evaluar
- Fallback siempre disponible

## Resultado de esta máquina (aceptación)

| Prueba | Resultado | Evidencia |
|---|---|---|
| Sin key → fallback | **PASS** | `/api/health` mode=`deterministic_fallback`; `/api/chat` responde |
| `/api/chat/llm` sin key | **BLOCKED** | `{llm_status:"BLOCKED", ...}` instrucciones de config |
| LLM real con provider | **NOT TESTED / BLOCKED** | No hay `OPENAI_API_KEY` ni `ANTHROPIC_API_KEY` en el entorno |
| Inventar números | N/A hasta key | System prompt + tools; costos del bundle/motor |

**No se marca LLM como funcional sin ejecución real con proveedor.**

## Cómo desbloquear

1. Exportar key en la shell del API.
2. `curl -s http://127.0.0.1:8000/api/health` → `llm_provider.mode=llm_available`.
3. `curl -s -X POST http://127.0.0.1:8000/api/chat/llm -H 'content-type: application/json' -d '{"scenario_id":"A_mejora","message":"¿Cuál es el beneficio neto prospectivo y de qué herramienta sale?"}'`
4. Verificar `mode` = `llm_openai` o `llm_anthropic`, `tools_used` incluye `evaluate_alternative`, y el neto coincide con el motor (−2000 en A prospectivo).
