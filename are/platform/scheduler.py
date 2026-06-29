"""Periodic health watch loop for the ops platform."""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Iterator

from are.platform.alerts import evaluate_all
from are.platform.registry import check_service_health, load_services
from are.sre.audit import append_audit


@dataclass
class WatchTick:
    services: list[dict[str, Any]] = field(default_factory=list)
    alerts: list[dict[str, Any]] = field(default_factory=list)
    timestamp: str = ""


def run_watch_tick(*, fire_incidents: bool = False) -> WatchTick:
    """Single health-check tick: probe services and evaluate alerts."""
    from datetime import datetime, timezone

    from are.platform.alerts import alert_to_incident

    tick = WatchTick(timestamp=datetime.now(timezone.utc).isoformat())
    for svc in load_services():
        result = check_service_health(svc)
        tick.services.append({"id": svc.id, "name": svc.name, **result})

    alerts = evaluate_all()
    tick.alerts = [a.to_dict() for a in alerts]

    append_audit(
        "watch_tick",
        "ops_watch",
        detail={"services": len(tick.services), "alerts": len(tick.alerts)},
    )

    if fire_incidents:
        for alert in alerts:
            alert_to_incident(alert)

    return tick


def watch_loop(
    interval_sec: float = 30.0,
    *,
    once: bool = False,
    fire_incidents: bool = False,
) -> Iterator[WatchTick]:
    """Yield watch ticks until interrupted (or once if --once)."""
    while True:
        yield run_watch_tick(fire_incidents=fire_incidents)
        if once:
            break
        time.sleep(interval_sec)
