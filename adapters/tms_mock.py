"""Mock TMS experimental — genera eventos versionados (NO es Avancargo real)."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
EVENT_DIR = ROOT / "data" / "experimental" / "tms_events"
EVENT_DIR.mkdir(parents=True, exist_ok=True)


class TmsEvent(BaseModel):
    event_id: str
    event_type: str
    occurred_at: float
    available_at: float
    source_id: str = "tms_mock"
    organization_id: str = "org_experimental_A"
    related_objects: dict[str, str] = Field(default_factory=dict)
    payload: dict[str, Any] = Field(default_factory=dict)
    units: dict[str, str] = Field(default_factory=dict)
    quality: str = "SIMULATED"
    provenance: str = "adapters/tms_mock"
    schema_version: str = "1.0"


class TmsMockAdapter:
    def __init__(self, path: Path | None = None):
        self.path = path or (EVENT_DIR / "stream.jsonl")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.path.write_text("")

    def _seen_ids(self) -> set[str]:
        ids = set()
        for line in self.path.read_text().splitlines():
            if not line.strip():
                continue
            ids.add(json.loads(line)["event_id"])
        return ids

    def ingest(self, event: TmsEvent) -> dict:
        seen = self._seen_ids()
        if event.event_id in seen:
            return {"status": "duplicate_skipped", "event_id": event.event_id}
        # validación de esquema vía pydantic ya hecha
        with self.path.open("a") as f:
            f.write(event.model_dump_json() + "\n")
        return {
            "status": "accepted",
            "event_id": event.event_id,
            "classification": "SIMULATED",
            "note": "Adaptador experimental — integración comercial real pendiente",
            "ingested_at": datetime.now(timezone.utc).isoformat(),
        }

    def list_events(self, limit: int = 50) -> list[dict]:
        lines = [ln for ln in self.path.read_text().splitlines() if ln.strip()]
        out = [json.loads(ln) for ln in lines[-limit:]]
        return out

    def status(self) -> dict:
        n = len([ln for ln in self.path.read_text().splitlines() if ln.strip()])
        h = hashlib.sha256(self.path.read_bytes()).hexdigest()[:16]
        return {
            "source_id": "tms_mock",
            "name": "TMS experimental (mock)",
            "status": "simulated_adapter",
            "n_records": n,
            "sha16": h,
            "note": "Avancargo/TMS compatible — adaptador experimental, integración real pendiente.",
            "classification": "SIMULATED",
        }


def seed_demo_events() -> list[dict]:
    adapter = TmsMockAdapter()
    samples = [
        TmsEvent(
            event_id="tms_demo_arrive_1",
            event_type="truck_arrived",
            occurred_at=10.0,
            available_at=10.0,
            related_objects={"truck": "T-01", "pad": "P0", "order": "O-100"},
            payload={"wait_start": True},
            units={},
        ),
        TmsEvent(
            event_id="tms_demo_unload_1",
            event_type="unloading_completed",
            occurred_at=11.2,
            available_at=11.2,
            related_objects={"truck": "T-01", "pad": "P0"},
            payload={"duration_h": 1.2, "delivered_t": 30.0, "believed_unload_h": 0.5},
            units={"duration_h": "h", "delivered_t": "t"},
        ),
    ]
    return [adapter.ingest(e) for e in samples]
