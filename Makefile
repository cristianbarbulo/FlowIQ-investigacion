.PHONY: setup test research research-criteria demo-api demo-web demo-bundle

setup:
	uv sync || true
	uv pip install fastapi uvicorn pydantic pandera duckdb httpx --python .venv/bin/python
	cd web && pnpm install

test:
	PYTHONPATH=. .venv/bin/python -m pytest -q

research:
	PYTHONPATH=. .venv/bin/python experiments/run_lab_v3.py
	PYTHONPATH=. .venv/bin/python scripts/build_demo_bundle.py
	PYTHONPATH=. .venv/bin/python experiments/run_criteria_compare.py

research-criteria:
	PYTHONPATH=. .venv/bin/python experiments/run_criteria_compare.py

demo-bundle:
	PYTHONPATH=. .venv/bin/python scripts/build_demo_bundle.py

demo-api:
	PYTHONPATH=. .venv/bin/uvicorn api.main:app --host 127.0.0.1 --port 8000

demo-web:
	cd web && pnpm dev
