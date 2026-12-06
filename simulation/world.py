"""Separación modelo verdadero vs creencia operativa.

Solo el evaluador instancia TrueWorld. Los métodos A–E reciben OperationalBelief
y un ObservationLog; nunca el TrueWorld.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class OperationalBelief:
    """Parámetros que cree el software logístico.

    Compatibilidad: unload_h / unload_night_h siguen siendo el núcleo V3.
    Extensión L17-final (opcionales, defaults = comportamiento anterior):
    - discharge_positions: posiciones simultáneas de descarga (congestión/colas).
    - crew_capacity_windows: ventanas [(t0,t1,positions)] de capacidad reducida.
    - stagger_min_gap_h: gap mínimo entre despachos (escalonamiento).
    - inventory_safety_stages: etapas extra de buffer preventivo.
    - congestion_per_truck_h: creencia de demora por camión concurrente (planificación).
    """

    unload_h: float = 0.5
    unload_night_h: float | None = None  # si set, ciclo depende de hora (mejora no escalar)
    load_h: float = 0.75
    speed_kmh: float = 40.0
    truck_capacity_t: float = 30.0
    sand_per_stage_t: float = 232.0
    stages_per_day: float = 8.0
    notes: str = "creencia inicial"
    # --- extensión modelo operativo (backward compatible) ---
    discharge_positions: int = 2
    crew_capacity_windows: list[tuple[float, float, int]] = field(default_factory=list)
    stagger_min_gap_h: float | None = None
    inventory_safety_stages: float | None = None
    congestion_per_truck_h: float | None = None

    def believed_unload_at(self, t_h: float) -> float:
        base = self.unload_h
        if self.unload_night_h is not None:
            hour = t_h % 24.0
            if hour >= 18.0 or hour < 6.0:
                base = float(self.unload_night_h)
        # capacidad de cuadrilla: si hay 1 posición, el planificador asume ciclo más lento
        pos = self.believed_discharge_positions(t_h)
        if pos < self.discharge_positions and self.discharge_positions > 0:
            base = float(base) * (self.discharge_positions / max(pos, 1))
        return float(base)

    def believed_discharge_positions(self, t_h: float) -> int:
        pos = max(1, int(self.discharge_positions or 1))
        for a, b, p in self.crew_capacity_windows or []:
            if float(a) <= float(t_h) < float(b):
                return max(1, int(p))
        return pos


@dataclass
class TrueWorld:
    """Generador de física real. Reservado al evaluador."""

    mechanism: str  # fixed | shift_slow | congestion | crew_change | noise | ...
    base_unload_h: float = 0.5
    shift_unload_h: float = 1.2
    congestion_per_truck_h: float = 0.35
    crew_window: tuple[float, float] = (24.0, 28.0)
    crew_unload_h: float = 1.8
    noise_sd: float = 0.05
    # causas alternativas (no son unload)
    n_trucks_override: int | None = None
    depot_stock_scale: float = 1.0
    distance_scale: float = 1.0
    pad_storage_t: float | None = None
    label_family: str = "adequate"  # wrong_assumption | alt_cause | adequate
    seed: int = 0

    def true_unload_h(self, t_h: float, trucks_at_pad: int, rng) -> float:
        m = self.mechanism
        if m == "fixed":
            u = self.base_unload_h
        elif m == "shift_slow":
            hour = t_h % 24.0
            u = self.shift_unload_h if (hour >= 18.0 or hour < 6.0) else self.base_unload_h
        elif m == "congestion":
            u = self.base_unload_h + self.congestion_per_truck_h * max(0, trucks_at_pad - 1)
        elif m == "crew_change":
            a, b = self.crew_window
            u = self.crew_unload_h if a <= t_h < b else self.base_unload_h
        elif m == "noise":
            u = max(0.1, self.base_unload_h + float(rng.normal(0.0, self.noise_sd)))
        else:
            # alt causes: unload físico sigue siendo el base
            u = self.base_unload_h
        return float(u)


@dataclass
class ObservationLog:
    """Información revelada por eventos. Sin futuro."""

    unload_events: list[dict[str, Any]] = field(default_factory=list)
    disruption_starts: list[dict[str, Any]] = field(default_factory=list)
    # note: disruption_starts NO incluye duration_h futura hasta que termina
    disruption_ends: list[dict[str, Any]] = field(default_factory=list)
    snapshots: list[dict[str, Any]] = field(default_factory=list)

    def as_of(self, t_h: float) -> "ObservationLog":
        return ObservationLog(
            unload_events=[e for e in self.unload_events if e["t_end"] <= t_h + 1e-9],
            disruption_starts=[e for e in self.disruption_starts if e["t"] <= t_h + 1e-9],
            disruption_ends=[e for e in self.disruption_ends if e["t"] <= t_h + 1e-9],
            snapshots=[e for e in self.snapshots if e["t"] <= t_h + 1e-9],
        )
