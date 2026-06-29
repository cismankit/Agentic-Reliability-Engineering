"""Workflow run history — persist runs to JSONL."""
from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from are.platform.paths import RUNS_PATH


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class WorkflowRun:
    id: str
    workflow: str
    autonomy: str
    started_at: str
    finished_at: str = ""
    duration_ms: int = 0
    passed: bool | None = None
    steps: list[dict[str, Any]] = field(default_factory=list)
    event_count: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "workflow": self.workflow,
            "autonomy": self.autonomy,
            "started_at": self.started_at,
            "finished_at": self.finished_at,
            "duration_ms": self.duration_ms,
            "passed": self.passed,
            "steps": self.steps,
            "event_count": self.event_count,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> WorkflowRun:
        return cls(
            id=data["id"],
            workflow=data.get("workflow", ""),
            autonomy=data.get("autonomy", ""),
            started_at=data.get("started_at", ""),
            finished_at=data.get("finished_at", ""),
            duration_ms=int(data.get("duration_ms", 0)),
            passed=data.get("passed"),
            steps=list(data.get("steps", [])),
            event_count=int(data.get("event_count", 0)),
            metadata=dict(data.get("metadata", {})),
        )


def _ensure_runs_file(path: Path | None = None) -> Path:
    p = path or RUNS_PATH
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists():
        p.write_text("", encoding="utf-8")
    return p


def record_run(
    workflow: str,
    *,
    autonomy: str,
    steps: list[dict[str, Any]] | None = None,
    passed: bool | None = None,
    event_count: int = 0,
    duration_ms: int = 0,
    started_at: str | None = None,
    metadata: dict[str, Any] | None = None,
    path: Path | None = None,
) -> WorkflowRun:
    """Append a workflow run record to runs.jsonl."""
    p = _ensure_runs_file(path)
    now = _now_iso()
    run = WorkflowRun(
        id=f"RUN-{uuid.uuid4().hex[:12]}",
        workflow=workflow,
        autonomy=autonomy,
        started_at=started_at or now,
        finished_at=now,
        duration_ms=duration_ms,
        passed=passed,
        steps=steps or [],
        event_count=event_count,
        metadata=metadata or {},
    )
    with p.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(run.to_dict(), default=str) + "\n")
    return run


def list_runs(*, limit: int = 50, workflow: str | None = None, path: Path | None = None) -> list[WorkflowRun]:
    p = path or RUNS_PATH
    if not p.exists():
        return []
    runs: list[WorkflowRun] = []
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            data = json.loads(line)
            run = WorkflowRun.from_dict(data)
            if workflow and run.workflow != workflow:
                continue
            runs.append(run)
        except (json.JSONDecodeError, KeyError):
            continue
    runs.sort(key=lambda r: r.started_at, reverse=True)
    return runs[:limit]


def get_run(run_id: str, path: Path | None = None) -> WorkflowRun | None:
    for run in list_runs(limit=10_000, path=path):
        if run.id == run_id:
            return run
    return None


def count_runs(path: Path | None = None) -> int:
    p = path or RUNS_PATH
    if not p.exists():
        return 0
    return sum(1 for line in p.read_text(encoding="utf-8").splitlines() if line.strip())
