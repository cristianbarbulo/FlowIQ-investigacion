# Ejecución local — demo L17 jurado

```bash
cd ~/Dev/Clientes/FlowIQ-investigacion
uv sync
uv run uvicorn api.main:app --host 127.0.0.1 --port 8000
```

```bash
cd web && pnpm install && pnpm dev
```

- UI: http://127.0.0.1:3000  
- API: http://127.0.0.1:8000/api/health · `/api/l17/demo` · `/api/l17/cases`

```bash
uv run pytest -q tests/test_l17_cases_engine.py tests/test_l17_demo.py tests/test_l17_battery.py
```

Lab / investigación antigua: `docs/lab/` (no es la pantalla de pitch).
