# FlowIQ — Demo L17 (Vaca Muerta Build)

Capa de decisión para **cambio de programa** de un set de fractura: muestra camiones/cuadrillas fuera de ventana, propone **A · mejor histórico** y **B · mejor del sistema** (solo si mejora), y **decide una persona**.

No es un TMS. No usa Google Maps. No despacha solo.

## Arranque (demo jurado)

```bash
cd ~/Dev/Clientes/FlowIQ-investigacion
source .venv/bin/activate   # o: uv run
PYTHONPATH=. uvicorn api.main:app --host 127.0.0.1 --port 8000
# otra terminal
cd web && pnpm install && pnpm dev
```

Abrir `http://127.0.0.1:3000` → pantalla L17.

## Pitch 2′ (formato Sabrina)

Ver `HACKATHON_DEMO_2MIN.md`.

## Datos

| Qué | Clasificación |
|-----|----------------|
| Arena/etapa (Adjunto IV) | REAL_PUBLIC → DERIVED |
| Programa set, camiones, cuadrillas | SIMULATED |
| USD/h | ASSUMPTION |

Detalle: `DATA_SOURCES.md` · límites: `LIMITATIONS_V3.md` · lab archivado: `docs/lab/`.

## Tests

```bash
PYTHONPATH=. .venv/bin/python -m pytest -q
PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_l17_demo.py
```

## Rama

`demo-l17-jury` — presentación. Investigación: `research-l17-acceptance`.
