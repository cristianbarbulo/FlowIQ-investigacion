"""Context Builder — contexto estructurado del servidor, no del historial libre."""

from __future__ import annotations

import json
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
BUNDLE = ROOT / "demo" / "precomputed" / "demo_bundle.json"


@dataclass
class AgentIdentity:
    organization_id: str = "org_experimental_A"
    user_id: str = "lab_user"
    user_role: str = "engineer_experimental"
    permissions: list[str] = field(
        default_factory=lambda: [
            "read_sources",
            "read_scenario",
            "run_evaluation_sandbox",
            "draft_experience",
            "approve_experimental",
        ]
    )
    session_id: str = field(default_factory=lambda: str(uuid.uuid4()))


@dataclass
class InvestigationContext:
    investigation_id: str
    scenario_id: str
    scenario_version: str
    campaign_id: str
    active_opportunity_id: str | None
    active_model_version: str
    investigation_state: str
    diagnosis_timestamp_h: float
    current_simulation_time_h: float
    data_cutoff_timestamp_h: float
    evaluation_horizon: str
    economics_claim_source: str
    objectives: dict[str, Any]
    evidence_summary: dict[str, Any]
    engine: dict[str, Any]
    identity: dict[str, Any]
    built_at: str

    def to_dict(self) -> dict:
        return asdict(self)


def build_context(
    scenario_id: str = "A_mejora",
    *,
    state: str = "IDLE",
    identity: AgentIdentity | None = None,
) -> InvestigationContext:
    identity = identity or AgentIdentity()
    b = json.loads(BUNDLE.read_text())
    if scenario_id not in b["scenarios"]:
        raise KeyError(f"escenario desconocido: {scenario_id}")
    s = b["scenarios"][scenario_id]
    econ = s.get("economics") or {}
    opp = s.get("opportunity") or {}
    return InvestigationContext(
        investigation_id=str(uuid.uuid4()),
        scenario_id=scenario_id,
        scenario_version="v3-final-prospective",
        campaign_id=f"demo_{scenario_id}",
        active_opportunity_id=scenario_id if opp.get("classification") == "candidate" else None,
        active_model_version="OperationalBelief.v3",
        investigation_state=state,
        diagnosis_timestamp_h=36.0,
        current_simulation_time_h=36.0,
        data_cutoff_timestamp_h=36.0,
        evaluation_horizon=econ.get("replay_mode") or "prospective_belief_change_at",
        economics_claim_source="prospective",
        objectives={
            "authorized_objective": "balanced",
            "continuity_priority": "medium",
            "economic_priority": "medium",
            "hard_constraints": ["no_negative_inventory", "no_overfill", "mass_balance", "max_inadmissible=0"],
            "note": "Preferencias ≠ restricciones duras",
        },
        evidence_summary={
            "n_sources": len(b.get("sources") or []),
            "n_unload_events": s.get("n_unload_events_as_of_tdiag"),
            "classification_env": s.get("classification_env"),
            "opportunity_classification": opp.get("classification"),
            "net_benefit_prospective": econ.get("net_benefit"),
            "historical_retrospective_available": bool(s.get("economics_retrospective_historical")),
            "missing_info": opp.get("missing_info") or [],
        },
        engine={
            "optimizer": "OR-Tools CP-SAT",
            "simulator": "SandLogisticsSimV2",
            "supported_params": ["unload_h", "unload_night_h"],
            "unsupported": ["full_water_logistics", "crew_roster_ot", "avancargo_live"],
            "max_eval_seconds": 120,
        },
        identity=asdict(identity),
        built_at=datetime.now(timezone.utc).isoformat(),
    )
