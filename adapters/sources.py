"""Estados de fuentes para la pantalla única."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from adapters.base import SourceStatus

ROOT = Path(__file__).resolve().parents[1]


def list_sources() -> list[dict]:
    raw = ROOT / "data" / "raw" / "adjunto_iv.csv"
    cal = ROOT / "data" / "calibration" / "vm_distributions_v3.json"
    sha = hashlib.sha256(raw.read_bytes()).hexdigest()[:16] if raw.exists() else "missing"
    n_cal = 0
    if cal.exists():
        n_cal = json.loads(cal.read_text()).get("n_calibration", 0)
    sources = [
        SourceStatus(
            "adjunto_iv",
            "Adjunto IV — datos.gob.ar",
            "public_fracture",
            "verified_public",
            "2026-12-06",
            5064,
            f"sha256:{sha}…",
            "REAL_PUBLIC",
            "No incluye tiempos de descarga ni decisiones logísticas.",
        ),
        SourceStatus(
            "calibration_vm",
            "Calibración Vaca Muerta",
            "derived",
            "verified_public",
            "2026-12-06",
            n_cal,
            str(cal.relative_to(ROOT)),
            "DERIVED",
            "Mediana arena/etapa reproducida por código.",
        ),
        SourceStatus(
            "tms_exp",
            "TMS experimental",
            "tms",
            "simulated_adapter",
            "lab",
            0,
            "adapters/tms_experimental",
            "SIMULATED",
            "Avancargo/TMS compatible — adaptador experimental, integración real pendiente.",
        ),
        SourceStatus(
            "inventory_exp",
            "Inventario experimental",
            "inventory",
            "simulated_adapter",
            "lab",
            0,
            "simulation",
            "SIMULATED",
            "",
        ),
        SourceStatus(
            "planning_exp",
            "Planificación experimental",
            "planning",
            "simulated_adapter",
            "lab",
            0,
            "simulation",
            "SIMULATED",
            "",
        ),
        SourceStatus(
            "erp_exp",
            "ERP experimental (costos)",
            "erp",
            "simulated_adapter",
            "lab",
            0,
            "flowiq_core/economics",
            "ASSUMPTION",
            "Costos hipotéticos de laboratorio.",
        ),
        SourceStatus(
            "memory",
            "Memoria de experiencias",
            "experience",
            "experimental",
            "lab",
            0,
            "results/v3/experiences_train_v3.json",
            "VALIDATED_EXPERIMENTAL",
            "Generadas por simulador, no por ingenieros reales.",
        ),
    ]
    return [s.to_dict() for s in sources]
