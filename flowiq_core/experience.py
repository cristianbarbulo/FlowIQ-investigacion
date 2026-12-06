"""Memoria de experiencias estructuradas — núcleo independiente del dominio."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class Experience:
    id: str
    org: str
    problem_type: str
    context: dict[str, Any]
    missing_info: list[str]
    decision: str
    policy: str
    expected: dict[str, float]
    observed: dict[str, float]
    constraints: dict[str, Any]
    evidence_level: str  # simulated | observed | hypothesis
    model_version: str
    permissions: str = "private"
    notes: str = ""
    tags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)

    @staticmethod
    def from_dict(d: dict) -> "Experience":
        return Experience(**{k: d[k] for k in Experience.__dataclass_fields__ if k in d})


class ExperienceMemory:
    def __init__(self, path: Path | None = None):
        self.path = path
        self.items: list[Experience] = []
        if path and path.exists():
            self.load(path)

    def add(self, exp: Experience) -> None:
        self.items.append(exp)

    def save(self, path: Path | None = None) -> None:
        p = path or self.path
        if p is None:
            raise ValueError("path requerido")
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps([e.to_dict() for e in self.items], indent=2))

    def load(self, path: Path) -> None:
        data = json.loads(path.read_text())
        self.items = [Experience.from_dict(d) for d in data]
        self.path = path

    def search_structured(self, query: dict[str, Any], k: int = 5) -> list[Experience]:
        scored = []
        for e in self.items:
            score = 0.0
            ctx = e.context
            if query.get("problem_type") and e.problem_type == query["problem_type"]:
                score += 2.0
            if query.get("kind") and ctx.get("kind") == query["kind"]:
                score += 2.0
            if "duration_h" in query and "duration_h" in ctx:
                score += max(0.0, 2.0 - abs(float(ctx["duration_h"]) - float(query["duration_h"])) / 6.0)
            if "n_active_sets" in query and "n_active_sets" in ctx:
                score += 1.0 if int(ctx["n_active_sets"]) == int(query["n_active_sets"]) else 0.0
            scored.append((score, e))
        scored.sort(key=lambda t: t[0], reverse=True)
        return [e for s, e in scored[:k] if s > 0]


def applicability(exp: Experience, current: dict[str, Any]) -> tuple[bool, str]:
    """Filtro duro: material, magnitud, restricciones. No asume que el caso barato es el mejor."""
    ctx = exp.context
    if current.get("material", "sand") != ctx.get("material", "sand"):
        return False, "material_incompatible"
    if float(current.get("duration_h", 0)) > 1.5 * float(ctx.get("duration_h", 1e9)) + 1e-9:
        return False, "disruption_much_longer"
    if int(current.get("depot_stock_total", 0)) < int(current.get("min_stock_required", 0)):
        return False, "insufficient_stock_now"
    if current.get("pad_storage_t", 1e9) < float(ctx.get("min_pad_storage_t", 0)):
        return False, "storage_too_small"
    if exp.observed.get("inadmissible", 0) > 0:
        return False, "source_was_inadmissible"
    # experiencia marcada como incompatible deliberada
    if "incompatible" in exp.tags:
        return False, "tagged_incompatible"
    return True, "ok"
