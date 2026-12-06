"""Contrato común de adaptadores."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class SourceStatus:
    source_id: str
    name: str
    kind: str
    status: str  # verified_public | experimental | simulated_adapter | real_pending | missing
    last_update: str
    n_records: int
    provenance: str
    classification: str  # REAL_PUBLIC | DERIVED | SIMULATED | ASSUMPTION
    note: str = ""

    def to_dict(self) -> dict[str, Any]:
        return self.__dict__.copy()


@dataclass
class AdapterResult:
    records: list[dict[str, Any]] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    duplicates_skipped: int = 0
