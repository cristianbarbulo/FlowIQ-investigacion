# Arquitectura del laboratorio

```
Eventos simulados (SimPy)
        │
        ▼
Context Engine (estado al decidir)
        │
        ├─► Baselines A/B/C (políticas)
        │
        ├─► Experience Memory + Applicability (FlowIQ)
        │         │
        │         ▼
        │    misma política/replanificación
        │
        ▼
Evidence / Metrics (costo, idle, inadmisibles)
        │
        ▼
Security Gateway (orgs A/B, export allowlist)
```

| Carpeta | Rol |
|---|---|
| `simulation/` | Entorno — no conoce FlowIQ |
| `baselines/` | Referencias convencionales |
| `flowiq_core/` | Memoria, aplicabilidad, decisión, seguridad |
| `domain_logistics/` | Reservado a adaptadores L17 (aún mínimo) |
| `experiments/` | Orquestación y CSV |
| `tests/` | Verificación |
| `data/` | Adjunto IV y calibración |

El producto del hackathon, si se construye, debe ser **otro repositorio**, respetando reglas de desarrollo previo.
