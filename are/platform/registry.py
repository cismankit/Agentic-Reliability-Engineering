"""Service registry — health endpoints, SLO targets, owners."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import yaml

from are.platform.paths import SERVICES_PATH


@dataclass
class Service:
    id: str
    name: str
    health_url: str
    owner: str = "unassigned"
    slo_target_pct: float = 99.9
    error_budget_remaining_pct: float = 100.0
    tags: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Service:
        return cls(
            id=data["id"],
            name=data.get("name", data["id"]),
            health_url=data.get("health_url", ""),
            owner=data.get("owner", "unassigned"),
            slo_target_pct=float(data.get("slo_target_pct", 99.9)),
            error_budget_remaining_pct=float(data.get("error_budget_remaining_pct", 100.0)),
            tags=list(data.get("tags", [])),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "health_url": self.health_url,
            "owner": self.owner,
            "slo_target_pct": self.slo_target_pct,
            "error_budget_remaining_pct": self.error_budget_remaining_pct,
            "tags": self.tags,
        }


def _ensure_services_file() -> None:
    if SERVICES_PATH.exists():
        return
    SERVICES_PATH.parent.mkdir(parents=True, exist_ok=True)
    default = {
        "services": [
            {
                "id": "demo-api",
                "name": "Demo API",
                "health_url": "http://localhost:8765/health",
                "owner": "platform-team",
                "slo_target_pct": 99.9,
                "error_budget_remaining_pct": 4.2,
                "tags": ["demo", "local"],
            }
        ]
    }
    SERVICES_PATH.write_text(yaml.dump(default, sort_keys=False), encoding="utf-8")


def load_services(path=None) -> list[Service]:
    p = path or SERVICES_PATH
    if p == SERVICES_PATH:
        _ensure_services_file()
    elif not p.exists():
        return []
    data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    return [Service.from_dict(s) for s in data.get("services", [])]


def get_service(service_id: str, path=None) -> Service | None:
    for svc in load_services(path):
        if svc.id == service_id:
            return svc
    return None


def register_service(service: Service, path=None) -> Service:
    p = path or SERVICES_PATH
    if p == SERVICES_PATH:
        _ensure_services_file()
    elif not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(yaml.dump({"services": []}, sort_keys=False), encoding="utf-8")
    services = load_services(p)
    updated = [s for s in services if s.id != service.id]
    updated.append(service)
    payload = {"services": [s.to_dict() for s in updated]}
    p.write_text(yaml.dump(payload, sort_keys=False), encoding="utf-8")
    return service


def check_service_health(service: Service, timeout: float = 2.0) -> dict[str, Any]:
    """Probe health_url; returns status dict (no exceptions)."""
    import urllib.error
    import urllib.request

    if not service.health_url:
        return {"service_id": service.id, "healthy": False, "status_code": 0, "error": "no health_url"}

    try:
        req = urllib.request.Request(service.health_url, method="GET")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            code = resp.getcode()
            return {
                "service_id": service.id,
                "healthy": 200 <= code < 300,
                "status_code": code,
            }
    except urllib.error.HTTPError as exc:
        return {
            "service_id": service.id,
            "healthy": False,
            "status_code": exc.code,
            "error": str(exc),
        }
    except Exception as exc:  # noqa: BLE001
        return {
            "service_id": service.id,
            "healthy": False,
            "status_code": 0,
            "error": str(exc),
        }
