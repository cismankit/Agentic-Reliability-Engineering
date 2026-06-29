"""Declarative runbook format (YAML) for SRE workflows."""
from __future__ import annotations

import pathlib
from dataclasses import dataclass, field
from typing import Any

import yaml

from are.sre.autonomy import AutonomyLevel

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
WORKFLOWS_DIR = pathlib.Path(__file__).resolve().parent / "workflows"


@dataclass
class Runbook:
    id: str
    name: str
    activity: str
    autonomy: AutonomyLevel
    description: str = ""
    observe: list[dict[str, Any]] = field(default_factory=list)
    decide: list[dict[str, Any]] = field(default_factory=list)
    act: list[dict[str, Any]] = field(default_factory=list)
    verify: list[dict[str, Any]] = field(default_factory=list)
    path: pathlib.Path | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any], path: pathlib.Path | None = None) -> Runbook:
        autonomy_raw = data.get("autonomy", "act-with-approval")
        return cls(
            id=data["id"],
            name=data.get("name", data["id"]),
            activity=data.get("activity", "oncall_runbooks"),
            autonomy=AutonomyLevel.from_str(str(autonomy_raw)),
            description=data.get("description", ""),
            observe=list(data.get("observe", [])),
            decide=list(data.get("decide", [])),
            act=list(data.get("act", [])),
            verify=list(data.get("verify", [])),
            path=path,
        )


def load_runbook(workflow_id: str, workflows_dir: pathlib.Path | None = None) -> Runbook:
    base = workflows_dir or WORKFLOWS_DIR
    path = base / f"{workflow_id}.yaml"
    if not path.exists():
        raise FileNotFoundError(f"workflow {workflow_id!r} not found at {path}")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"invalid runbook at {path}")
    return Runbook.from_dict(data, path=path)


def list_workflows(workflows_dir: pathlib.Path | None = None) -> list[Runbook]:
    base = workflows_dir or WORKFLOWS_DIR
    if not base.exists():
        return []
    books: list[Runbook] = []
    for path in sorted(base.glob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and "id" in data:
            books.append(Runbook.from_dict(data, path=path))
    return books
