"""Aislamiento entre organizaciones y control de exportación."""

from __future__ import annotations

from dataclasses import dataclass

from .experience import Experience


ALLOWED_SHARE_FIELDS = {
    "problem_type",
    "context_safe",
    "decision",
    "policy",
    "expected_safe",
    "observed_safe",
    "constraints_safe",
    "evidence_level",
    "model_version",
    "notes_safe",
}

FORBIDDEN_CONTEXT_KEYS = {
    "price",
    "contract",
    "future_schedule",
    "company_name",
    "gps_raw",
    "personal_id",
}


@dataclass
class Org:
    id: str
    name: str


class SecurityGateway:
    def __init__(self):
        self.orgs: dict[str, Org] = {}
        self.private_store: dict[str, list[Experience]] = {}
        self.shared: list[dict] = []
        self.audit: list[dict] = []

    def register(self, org: Org) -> None:
        self.orgs[org.id] = org
        self.private_store.setdefault(org.id, [])

    def put_private(self, org_id: str, exp: Experience) -> None:
        if org_id not in self.orgs:
            raise PermissionError("org desconocida")
        self.private_store[org_id].append(exp)
        self.audit.append({"action": "put_private", "org": org_id, "exp": exp.id})

    def get_private(self, org_id: str, requester: str) -> list[Experience]:
        if requester != org_id:
            self.audit.append({"action": "deny_private", "org": org_id, "requester": requester})
            raise PermissionError("acceso denegado a memoria privada")
        return list(self.private_store.get(org_id, []))

    def share(self, org_id: str, exp: Experience) -> dict | None:
        """Exporta solo campos permitidos. Bloquea si hay claves prohibidas."""
        ctx = exp.context
        if any(k in ctx for k in FORBIDDEN_CONTEXT_KEYS):
            self.audit.append({"action": "block_share", "org": org_id, "exp": exp.id, "reason": "forbidden_key"})
            return None
        safe = {
            "id": f"{org_id}:{exp.id}",
            "problem_type": exp.problem_type,
            "context_safe": {
                k: v
                for k, v in ctx.items()
                if k
                in {
                    "kind",
                    "duration_h",
                    "n_active_sets",
                    "material",
                    "min_pad_storage_t",
                }
            },
            "decision": exp.decision,
            "policy": exp.policy,
            "observed_safe": {
                k: exp.observed.get(k)
                for k in ("set_idle_h", "cost_usd", "shortfalls", "inadmissible")
                if k in exp.observed
            },
            "evidence_level": exp.evidence_level,
            "model_version": exp.model_version,
            "permissions": "shared",
        }
        self.shared.append(safe)
        self.audit.append({"action": "share", "org": org_id, "exp": exp.id})
        return safe

    def read_shared(self, requester: str) -> list[dict]:
        self.audit.append({"action": "read_shared", "requester": requester})
        return list(self.shared)
