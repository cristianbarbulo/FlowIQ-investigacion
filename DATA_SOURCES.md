# Fuentes de datos

Fecha de acceso: 2026-12-06.

## Adjunto IV — fractura de pozos

- Catálogo CKAN (datos.gob.ar): `datos-de-fractura-de-pozos-adjunto-iv`
- URL de descarga efectiva (recurso actualizado):  
  https://datos.energia.gob.ar/dataset/77b0fc80-5850-4b00-bf5b-2fc2bf32c950/resource/499aab37-216e-45b6-9a10-37f765f6bda1/download/datos_de_fractura_de_pozos_de_hidrocarburos_adjunto_iv_actualizacion_diaria_208.csv
- La URL antigua publicada en algunos listados (`…/2280ad92-…/…actualizacin-diaria.csv`) responde **404**.
- Archivo local: `data/raw/adjunto_iv.csv`
- SHA-256: `89667938ced0fe4fb7d80809f2985b17822348f045c15ace214b0c80ba91ef40`
- Tamaño: 1 380 649 bytes
- `last_modified` declarado por CKAN: 2026-11-26
- Filas: 5 064 · Columnas: 30

## GIS Neuquén

- Portal: https://hidrocarburos.energianeuquen.gob.ar/gis  
- Estado en esta pasada: **no descargado todavía**. Las distancias depósito–pad del simulador son **ASSUMPTION**.

## Prensa sectorial (contexto, no auditoría)

- Notas de junio 2026 sobre etapas y arena en Vaca Muerta: cifras de prensa; dos medios se contradicen sobre si las etapas caídas fueron por logística. No se usan para monetizar pérdidas de cuenca.
- Tiempos Entre Ríos–Neuquén 70–75 h vs 48 h (Evento / Planeta Camión): una sola línea informativa; **REFERENCE débil**. En la demo L17 alimenta el contexto “camiones ya en ruta / fuera de ventana”; **no** fuerza los km lab del SimPy.

## Calibración V3 (reproducible)

- Script implícito → `data/calibration/vm_distributions_v3.json`
- Manifiesto → `data/manifests/DATA_PROVENANCE_MANIFEST.json`
- n calibración VM: 2871 · p50 arena/etapa: **232.286 t** (no hardcodeada en UI)
- Limitación explícita: el Adjunto IV **no** trae tiempos de descarga, GPS, pedidos ni costos contractuales.

## Clasificación

| Variable en el laboratorio | Clase |
|---|---|
| Etapas, arena, agua, fechas, empresa (Adjunto IV) | REAL_PUBLIC |
| Arena por etapa (mediana VM filtrada ≈ 232 t) | DERIVED |
| Capacidad de camión (demo L17 usa 36 t) | ASSUMPTION / REFERENCE |
| Consumo 8 etapas/día productivo | ASSUMPTION |
| Costos USD/h de set y camión | ASSUMPTION |
| Stocks, flota, distancias, interrupciones del lab | SIMULATED |
| Decisiones de ingenieros reales | No usadas / no inventadas |
