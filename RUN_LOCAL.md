# Ejecución local

```bash
cd ~/Dev/Clientes/FlowIQ-investigacion
python3 -m venv .venv && source .venv/bin/activate   # o usar .venv existente
uv pip install -e . || uv pip install -r <(echo) # ver pyproject.toml
uv pip install fastapi uvicorn pydantic --python .venv/bin/python
PYTHONPATH=. .venv/bin/python -m pytest -q
PYTHONPATH=. .venv/bin/uvicorn api.main:app --host 127.0.0.1 --port 8000
# otra terminal
cd web && pnpm install && pnpm dev
```

UI: http://127.0.0.1:3000  
API: http://127.0.0.1:8000/api/health  

LLM obligatorio para chat/agente: copiar `.env.example` → `.env` y poner `OPENAI_API_KEY` o `ANTHROPIC_API_KEY` **solo en el servidor**. Sin key → **ERROR** explícito (sin fallback determinista).

No hace falta Postgres/Firebase: el lab usa `demo/precomputed/demo_bundle.json`, CSV/JSON de `data/` y SQLite local de memoria.

Benchmark agente:

```bash
PYTHONPATH=. .venv/bin/python experiments/agent_benchmark/run_agent_benchmark.py
```

Playwright:

```bash
# API + web arriba
cd web && pnpm exec playwright install chromium
PLAYWRIGHT_BASE_URL=http://127.0.0.1:3000 pnpm exec playwright test
```

No incluir `.env` ni keys en ZIP/repo.
