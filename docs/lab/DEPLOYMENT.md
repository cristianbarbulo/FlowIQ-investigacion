# DEPLOYMENT

## Local (obligatorio)

```bash
cd ~/Dev/Clientes/FlowIQ-investigacion
uv sync   # o: uv pip install -e . && uv pip install fastapi uvicorn
PYTHONPATH=. .venv/bin/python experiments/run_lab_v3.py   # regenera results/v3 + demo bundle si hace falta
PYTHONPATH=. .venv/bin/python - <<'PY'
# regenerar demo bundle
exec(open('demo/build_bundle.py').read()) if False else None
PY
PYTHONPATH=. .venv/bin/uvicorn api.main:app --host 127.0.0.1 --port 8000
cd web && pnpm install && pnpm dev
```

Abrir http://127.0.0.1:3000 — API http://127.0.0.1:8000/api/health.

Sin LLM: el chat usa modo determinista.

## Tests

```bash
PYTHONPATH=. .venv/bin/python -m pytest -q
```

## Vercel

- Desplegar `web/` como proyecto Next.js.
- `NEXT_PUBLIC_API_URL` → URL del backend de cálculo.
- **No** asumir que OR-Tools + SimPy corren en serverless de Vercel; usar servicio Python separado (Render/VM) o resultados precomputados (`demo/precomputed/demo_bundle.json`).
- Secretos solo en servidor; nunca en el bundle del navegador.

## Makefile

Ver `Makefile` (`setup`, `test`, `research`, `demo-api`, `demo-web`).
