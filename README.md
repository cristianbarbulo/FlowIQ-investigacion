# FlowIQ — laboratorio de investigación L17

**Collective Engineering Intelligence** · Vaca Muerta Build 2026 · Mesa 14  
Laboratorio experimental. **No** es el producto del hackathon.

Desafío: [L17 — sincronizar sets, arena y cuadrillas](https://vacamuertabuild.com.ar/desafios).

## Estado

- **Etapa 1** (políticas de despacho): archivada en `results/v1/`, dictamen `GO_NO_GO.md`. Rama `research-l17`.
- **Etapa 2** (mejora de supuestos operativos): rama `research-l17-etapa2`. Dictamen `GO_NO_GO_V2.md` — **GO CONDICIONAL**.

## Arranque

```bash
cd ~/Dev/Clientes/FlowIQ-investigacion
source .venv/bin/activate
.venv/bin/python -m pytest tests/ -q
PYTHONPATH=. .venv/bin/python experiments/run_lab_v2.py
```

## Orden de evidencia V2

1. `AUDIT_RESPONSE.md` / `HYPOTHESIS_V2.md` / `EXPERIMENT_PROTOCOL_V2.md`
2. `simulation/model_v2.py` + `tests/test_audit_fixes.py`
3. `flowiq_core/improvement.py`
4. `results/v2/` + `charts/v2/`
5. `RESULTS_V2.md` → `GO_NO_GO_V2.md`

## Hallazgo corto V2

FlowIQ reduce falsos positivos frente a memoria ingenua.  
No supera al diagnóstico convencional por eventos en detección ni en −5 % de costo.
