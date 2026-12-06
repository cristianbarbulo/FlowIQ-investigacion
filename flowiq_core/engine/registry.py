"""Domain Capability Registry — qué puede evaluarse de verdad."""

from __future__ import annotations

from typing import Any

CAPABILITY_REGISTRY: dict[str, dict[str, Any]] = {
    "unload_regime": {
        "capability_id": "unload_regime",
        "name": "Regímenes de descarga",
        "domain": "L17",
        "version": "v3-final+engine",
        "status": "AVAILABLE",
        "parameters": ["unload_h", "unload_night_h"],
        "units": {"unload_h": "h", "unload_night_h": "h"},
        "ranges": {"unload_h": [0.1, 4.0], "unload_night_h": [0.1, 4.0]},
        "evaluation_tools": ["evaluate_alternative", "evaluate_strategy"],
        "limitations": "Caso particular del modelo histórico V3.",
        "validation": "VALIDATED_EXPERIMENTAL",
    },
    "congestion_queues": {
        "capability_id": "congestion_queues",
        "name": "Congestión y colas de descarga",
        "domain": "L17",
        "version": "engine-1",
        "status": "EXPERIMENTAL",
        "parameters": ["discharge_positions", "congestion_per_truck_h", "stagger_min_gap_h"],
        "units": {
            "discharge_positions": "positions",
            "congestion_per_truck_h": "h/truck",
            "stagger_min_gap_h": "h",
        },
        "ranges": {
            "discharge_positions": [1, 6],
            "congestion_per_truck_h": [0.0, 2.0],
            "stagger_min_gap_h": [0.0, 2.0],
        },
        "evaluation_tools": ["evaluate_strategy", "compare_strategy_set"],
        "limitations": (
            "Cola explícita vía Resource SimPy; congestion_per_truck_h es creencia de planificación, "
            "no doble conteo físico si TrueWorld ya aplica congestion."
        ),
        "validation": "LAB_PILOT",
    },
    "crew_availability": {
        "capability_id": "crew_availability",
        "name": "Disponibilidad de cuadrillas de recepción",
        "domain": "L17",
        "version": "engine-1",
        "status": "EXPERIMENTAL",
        "parameters": ["crew_capacity_windows", "discharge_positions"],
        "units": {"crew_capacity_windows": "[(t0_h,t1_h,positions)]"},
        "ranges": {},
        "evaluation_tools": ["evaluate_strategy"],
        "limitations": (
            "Modela cuadrillas de recepción/descarga, NO cuadrillas de fractura completas. "
            "Capacidad temporal vía ocupación de slots."
        ),
        "validation": "LAB_PILOT",
    },
    "inventory_policy": {
        "capability_id": "inventory_policy",
        "name": "Política de inventario preventivo",
        "domain": "L17",
        "version": "engine-1",
        "status": "EXPERIMENTAL",
        "parameters": ["inventory_safety_stages"],
        "units": {"inventory_safety_stages": "stages"},
        "ranges": {"inventory_safety_stages": [0.0, 4.0]},
        "evaluation_tools": ["evaluate_strategy"],
        "limitations": "Buffer adicional sobre coverage_gap; no es ERP de inventario.",
        "validation": "LAB_PILOT",
    },
    "composite_strategy": {
        "capability_id": "composite_strategy",
        "name": "Composición de estrategias compatibles",
        "domain": "L17",
        "version": "engine-1",
        "status": "EXPERIMENTAL",
        "parameters": ["ops[]"],
        "units": {},
        "ranges": {},
        "evaluation_tools": ["compare_strategy_set"],
        "limitations": "Evalúa A, B y A+B; no suma beneficios automáticamente.",
        "validation": "LAB_PILOT",
    },
    "water_crew_fracture_full": {
        "capability_id": "water_crew_fracture_full",
        "name": "Logística integral agua + cuadrillas de fractura",
        "domain": "L17",
        "version": "n/a",
        "status": "UNSUPPORTED",
        "parameters": [],
        "units": {},
        "ranges": {},
        "evaluation_tools": [],
        "limitations": "Fuera de alcance del lab actual.",
        "validation": "NONE",
    },
}


def list_capabilities(status: str | None = None) -> list[dict]:
    rows = list(CAPABILITY_REGISTRY.values())
    if status:
        rows = [r for r in rows if r["status"] == status]
    return rows


def get_capability(capability_id: str) -> dict | None:
    return CAPABILITY_REGISTRY.get(capability_id)
