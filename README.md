# FlowIQ — laboratorio de investigación L17

**Collective Engineering Intelligence** · Vaca Muerta Build 2026 · Mesa 14  
Laboratorio experimental. **No** es el producto del hackathon.

Desafío: [L17 — sincronizar sets, arena y cuadrillas](https://vacamuertabuild.com.ar/desafios).

## Estado

Dictamen actual: **GO CONDICIONAL** (`GO_NO_GO.md`).  
ReservoirIQ (E21) fue **eliminado** de esta máquina para no confundir agentes futuros.

## Arranque

```bash
cd ~/Dev/Clientes/FlowIQ-investigacion
source .venv/bin/activate   # o: uv venv && uv pip install -e .
.venv/bin/python -m pytest tests/ -q
PYTHONPATH=. .venv/bin/python experiments/run_lab.py
```

## Orden de evidencia

1. `INDUSTRY_RESEARCH.md` / `COMPETITIVE_MATRIX.csv` / `HYPOTHESIS.md`
2. `DATA_SOURCES.md` + `data/raw/adjunto_iv.csv`
3. `EXPERIMENT_PROTOCOL.md` (umbrales congelados)
4. `simulation/` + `tests/`
5. `results/` + `charts/`
6. `GO_NO_GO.md`

## Hallazgo corto

El filtro de aplicabilidad evita que la memoria elija políticas peores (D → `none`).  
No supera de forma estable al horizonte móvil (C) en costo hipotético (−5 % no cumplido).
