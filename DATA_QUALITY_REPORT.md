# Calidad de datos — Adjunto IV

Fecha: 2026-12-06.

## Resumen

- Filas totales: 5064
- Neuquina no convencional: 3886
- Formación Vaca Muerta (texto): 3147
- SHA-256: `89667938ced0fe4fb7d80809f2985b17822348f045c15ace214b0c80ba91ef40`

## Controles

Sobre Vaca Muerta (`n=3147`):

- Duplicados idpozo+fecha_inicio: 5
- Arena total ≤ 0: 0
- Etapas ≤ 0: 0
- Duración calendario negativa: 33
- Duración NA: 0

## Calibración usada en el laboratorio

Filtro: Vaca Muerta, no convencional, 0≤días≤120, etapas≥5, arena>0. `n=2871`.

| Indicador | p10 | p50 | p90 |
|---|---:|---:|---:|
| Arena t/etapa | 194.4 | 232.3 | 249.4 |
| Etapas/pozo | 11 | 40 | 58 |
| Días calendario/pozo | 8 | 22 | 40 |

**No** se interpreta la duración calendario como horas productivas del set.
**No** se deducen esperas de camiones.

## Exclusiones

- Convencional y tight fuera del subset VM.
- Filas con etapas&lt;5 o duración absurda (&gt;120 días) fuera de la calibración (permanecen en el parquet crudo filtrado por formación).
