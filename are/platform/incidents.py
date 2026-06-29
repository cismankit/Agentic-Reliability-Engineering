"""Incident manager — create, update, resolve incidents in JSON store."""
from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from are.platform.paths import INCIDENTS_PATH


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class Incident:
    id: str
    title: str
    severity: str
    status: str
    service: str = ""
    description: str = ""
    runbook: str = ""
    created_at: str = ""
    updated_at: str = ""
    resolved_at: str | None = None
    alert_id: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Incident:
        return cls(
            id=data["id"],
            title=data.get("title", ""),
            severity=data.get("severity", "info"),
            status=data.get("status", "open"),
            service=data.get("service", ""),
            description=data.get("description", ""),
            runbook=data.get("runbook", ""),
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
            resolved_at=data.get("resolved_at"),
            alert_id=data.get("alert_id", ""),
            metadata=dict(data.get("metadata", {})),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "severity": self.severity,
            "status": self.status,
            "service": self.service,
            "description": self.description,
            "runbook": self.runbook,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "resolved_at": self.resolved_at,
            "alert_id": self.alert_id,
            "metadata": self.metadata,
        }


def _ensure_store(path=None) -> None:
    p = path or INCIDENTS_PATH
    if p.exists():
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"incidents": []}, indent=2) + "\n", encoding="utf-8")


def _load_raw(path=None) -> dict[str, Any]:
    p = path or INCIDENTS_PATH
    _ensure_store(p)
    return json.loads(p.read_text(encoding="utf-8"))


def _save_raw(data: dict[str, Any], path=None) -> None:
    p = path or INCIDENTS_PATH
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def list_incidents(*, status: str | None = None, path=None) -> list[Incident]:
    raw = _load_raw(path)
    incidents = [Incident.from_dict(i) for i in raw.get("incidents", [])]
    if status:
        incidents = [i for i in incidents if i.status == status]
    return sorted(incidents, key=lambda i: i.created_at, reverse=True)


def get_incident(incident_id: str, path=None) -> Incident | None:
    for inc in list_incidents(path=path):
        if inc.id == incident_id:
            return inc
    return None


def _next_id(path=None) -> str:
    existing = list_incidents(path=path)
    nums = []
    for inc in existing:
        if inc.id.startswith("INC-"):
            try:
                nums.append(int(inc.id.split("-", 1)[1]))
            except ValueError:
                pass
    n = max(nums, default=0) + 1
    return f"INC-{n:03d}"


def create_incident(
    title: str,
    *,
    severity: str = "warning",
    service: str = "",
    description: str = "",
    runbook: str = "",
    alert_id: str = "",
    metadata: dict[str, Any] | None = None,
    path=None,
) -> Incident:
    p = path or INCIDENTS_PATH
    raw = _load_raw(p)
    now = _now_iso()
    incident = Incident(
        id=_next_id(p),
        title=title,
        severity=severity,
        status="open",
        service=service,
        description=description,
        runbook=runbook,
        created_at=now,
        updated_at=now,
        alert_id=alert_id,
        metadata=metadata or {},
    )
    raw.setdefault("incidents", []).append(incident.to_dict())
    _save_raw(raw, p)
    try:
        from are.platform.events import emit

        emit(
            "incident.created",
            id=incident.id,
            title=incident.title,
            severity=incident.severity,
            service=incident.service,
            status=incident.status,
        )
    except Exception:  # noqa: BLE001
        pass
    return incident


def update_incident(incident_id: str, **fields: Any) -> Incident | None:
    raw = _load_raw()
    for item in raw.get("incidents", []):
        if item["id"] == incident_id:
            for key, value in fields.items():
                if key in item and value is not None:
                    item[key] = value
            item["updated_at"] = _now_iso()
            _save_raw(raw)
            return Incident.from_dict(item)
    return None


def resolve_incident(incident_id: str, path=None) -> Incident | None:
    now = _now_iso()
    raw = _load_raw(path)
    for item in raw.get("incidents", []):
        if item["id"] == incident_id:
            item["status"] = "resolved"
            item["resolved_at"] = now
            item["updated_at"] = now
            _save_raw(raw, path)
            inc = Incident.from_dict(item)
            try:
                from are.platform.events import emit

                emit(
                    "incident.resolved",
                    id=inc.id,
                    title=inc.title,
                    severity=inc.severity,
                    service=inc.service,
                    status=inc.status,
                )
            except Exception:  # noqa: BLE001
                pass
            return inc
    return None


def open_count(path=None) -> int:
    return len(list_incidents(status="open", path=path))
