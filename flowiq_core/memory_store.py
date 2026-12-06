"""Memoria colectiva persistente (SQLite local)."""

from __future__ import annotations

import json
import sqlite3
import uuid
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from flowiq_core.experience import Experience


DEFAULT_DB = Path(__file__).resolve().parents[1] / "data" / "local" / "collective_memory.sqlite3"


class CollectiveMemoryStore:
    def __init__(self, path: Path | None = None):
        self.path = path or DEFAULT_DB
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._init()

    def _conn(self) -> sqlite3.Connection:
        c = sqlite3.connect(self.path)
        c.row_factory = sqlite3.Row
        return c

    def _init(self) -> None:
        with self._conn() as c:
            c.execute(
                """
                CREATE TABLE IF NOT EXISTS experiences (
                  id TEXT PRIMARY KEY,
                  org TEXT NOT NULL,
                  problem_type TEXT,
                  context_json TEXT,
                  decision TEXT,
                  policy TEXT,
                  observed_json TEXT,
                  evidence_level TEXT,
                  model_version TEXT,
                  approval_status TEXT,
                  version INTEGER,
                  superseded_by TEXT,
                  author_experimental TEXT,
                  created_at TEXT,
                  limitations TEXT,
                  applicability_json TEXT,
                  tags_json TEXT,
                  raw_json TEXT
                )
                """
            )

    def save_experience(
        self,
        exp: Experience,
        *,
        approval_status: str = "approved_experimental",
        author_experimental: str = "lab",
        limitations: str = "",
        applicability: dict | None = None,
        version: int = 1,
        superseded_by: str | None = None,
    ) -> str:
        eid = exp.id or str(uuid.uuid4())
        exp.id = eid
        now = datetime.now(timezone.utc).isoformat()
        with self._conn() as c:
            c.execute(
                """
                INSERT OR REPLACE INTO experiences (
                  id, org, problem_type, context_json, decision, policy, observed_json,
                  evidence_level, model_version, approval_status, version, superseded_by,
                  author_experimental, created_at, limitations, applicability_json, tags_json, raw_json
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """,
                (
                    eid,
                    exp.org,
                    exp.problem_type,
                    json.dumps(exp.context),
                    exp.decision,
                    exp.policy,
                    json.dumps(exp.observed),
                    exp.evidence_level,
                    exp.model_version,
                    approval_status,
                    version,
                    superseded_by,
                    author_experimental,
                    now,
                    limitations,
                    json.dumps(applicability or {}),
                    json.dumps(exp.tags),
                    json.dumps(asdict(exp)),
                ),
            )
        return eid

    def supersede(self, old_id: str, new_exp: Experience, **kwargs: Any) -> str:
        new_id = self.save_experience(new_exp, version=kwargs.pop("version", 2), **kwargs)
        with self._conn() as c:
            c.execute(
                "UPDATE experiences SET superseded_by=?, approval_status=? WHERE id=?",
                (new_id, "superseded", old_id),
            )
        return new_id

    def list_active(self, org: str | None = None) -> list[dict]:
        q = "SELECT * FROM experiences WHERE approval_status NOT IN ('rejected','superseded')"
        args: tuple = ()
        if org:
            q += " AND org=?"
            args = (org,)
        with self._conn() as c:
            rows = c.execute(q, args).fetchall()
        return [dict(r) for r in rows]

    def to_memory_items(self, org: str | None = None) -> list[Experience]:
        out = []
        for r in self.list_active(org):
            raw = json.loads(r["raw_json"])
            out.append(Experience.from_dict(raw))
        return out

    def reject(self, eid: str) -> None:
        with self._conn() as c:
            c.execute("UPDATE experiences SET approval_status='rejected' WHERE id=?", (eid,))
