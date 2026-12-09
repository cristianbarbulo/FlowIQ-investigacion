# UI_ACCEPTANCE

Fecha: 2026-12-06. Pantalla única `/` — sin rutas de producto adicionales.

## Checklist

| Ítem | Resultado | Notas |
|---|---|---|
| Una sola pantalla de trabajo | PASS | `web/app/page.tsx` → Dashboard |
| Sin overflow horizontal | PASS* | `max-w-[100vw] overflow-x-hidden`; grid responsive |
| 1440×900 / 1280×800 | PASS | Playwright jury-flow |
| Header profesional | PASS | FlowIQ · Collective Engineering Intelligence · L17 · LAB · GO CONDICIONAL · Modo jurado |
| KPIs: desviación, desempeño, evidencia, neto | PASS | Horizonte **prospectivo** etiquetado; neto −2000 en A |
| No mostrar 68448 como claim | PASS | API omite `economics_retrospective_historical` del payload principal |
| Fuentes en tarjetas compactas | PASS | Expandibles; hash truncado / tech-detail |
| Comparador central legible | PASS | Continuidad / Eficiencia económica / Conservador / Exploración / Mi criterio |
| Sin JSON crudo en flujo principal | PASS | Draft de criterio humano en texto |
| Asistente tools | PASS | Fallback local; LLM si hay key |
| Gráfico aprendizaje entre campañas | PASS | `/charts/learning_across_campaigns.png` |
| Modo jurado | PASS | Colapsa franja científica |
| Captura final | PASS | `demo/screenshots/flowiq_1440x900.png` |

\*Validar visualmente tras rebuild; Playwright comprueba textos y viewports.

## Playwright

```bash
# API :8000 + web :3000
cd web && PLAYWRIGHT_BASE_URL=http://127.0.0.1:3000 pnpm exec playwright test
pnpm exec playwright screenshot --viewport-size=1440,900 http://127.0.0.1:3000 ../demo/screenshots/flowiq_1440x900.png
```

## Diferenciación de horizontes (UI)

| Etiqueta | Significado |
|---|---|
| Prospectivo (t diagnóstico) | Claim vigente de demo |
| Retrospectivo histórico | Solo endpoint `/historical-retrospective` — no UI principal |
| Entre campañas | Experimento P1 / gráfico |
| ASSUMPTION | Tarifas de laboratorio |
| Campo | No disponible (H8 pendiente) |
