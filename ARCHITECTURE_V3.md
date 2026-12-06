# ARCHITECTURE V3

## Separación científica

```
TrueWorld (evaluador) ──inaccesible──► ObservationLog.as_of(t)
OperationalBelief (planificador) ──► policy_ortools (CP-SAT)
FlowIQ diagnose_* ──► proposed_change ──► apply_opportunity
Replay con MISMO policy_ortools + belief nuevo ──► Metrics
```

## Capas

| Capa | Tecnología | Rol |
|---|---|---|
| Datos públicos | Adjunto IV / pandas | Calibración |
| Adaptadores | `adapters/` | Contratos experimentales |
| Simulación | SimPy `model_v2` | Mundo discreto |
| Optimización | OR-Tools CP-SAT | Asignación viajes |
| Diagnóstico | `flowiq_core/improvement` | Oportunidades |
| Memoria | `experience` + aplicabilidad | CBR estructurado |
| Economía / score | `economics`, `scoring` | Determinista |
| API | FastAPI | Contratos UI |
| UI | Next.js pantalla única | Demo |
| LLM | Opcional | Solo herramientas; modo determinista sin API |

## Despliegue

- Local: API Python + `web` Next.js (obligatorio para demo científica).
- Vercel: frontend OK; backend con OR-Tools/SimPy preferible fuera de serverless (ver DEPLOYMENT.md).
