"""Aggregate platform status for CLI and dashboard."""
from __future__ import annotations

from typing import Any

from are.platform.alerts import evaluate_all
from are.platform.incidents import list_incidents, open_count
from are.platform.paths import METRICS_FILE
from are.platform.registry import check_service_health, load_services
from are.sre.audit import read_recent
from are.sre.runbook import list_workflows


def platform_status() -> dict[str, Any]:
    services = load_services()
    health_results = []
    healthy_count = 0
    for svc in services:
        h = check_service_health(svc)
        health_results.append({"service": svc.to_dict(), "health": h})
        if h.get("healthy"):
            healthy_count += 1

    alerts = [a.to_dict() for a in evaluate_all()]
    open_incidents = list_incidents(status="open")
    metrics = {}
    if METRICS_FILE.exists():
        import json

        metrics = json.loads(METRICS_FILE.read_text(encoding="utf-8"))

    return {
        "services_total": len(services),
        "services_healthy": healthy_count,
        "services": health_results,
        "open_incidents": len(open_incidents),
        "incidents": [i.to_dict() for i in open_incidents[:10]],
        "recent_alerts": alerts[:10],
        "alert_count": len(alerts),
        "slo": {
            "target_pct": metrics.get("slo_target_pct", 99.9),
            "budget_remaining_pct": metrics.get("error_budget_remaining_pct", 100),
            "burn_rate_1h": metrics.get("burn_rate_1h", 0),
        },
        "workflows": len(list_workflows()),
        "recent_audit": read_recent(limit=8),
        "open_incident_count": open_count(),
    }


def ascii_dashboard(status: dict[str, Any] | None = None) -> str:
    s = status or platform_status()
    lines = [
        "╔══════════════════════════════════════════════════╗",
        "║           ARE Ops Platform — Dashboard           ║",
        "╠══════════════════════════════════════════════════╣",
        f"║  Services: {s['services_healthy']}/{s['services_total']} healthy"
        + " " * (28 - len(str(s['services_healthy'])) - len(str(s['services_total'])))
        + "║",
        f"║  Open incidents: {s['open_incidents']:<28}║",
        f"║  Active alerts:  {s['alert_count']:<28}║",
        f"║  SLO budget:     {s['slo']['budget_remaining_pct']}% remaining"
        + " " * max(0, 15 - len(str(s['slo']['budget_remaining_pct'])))
        + "║",
        f"║  Burn rate 1h:   {s['slo']['burn_rate_1h']}x"
        + " " * max(0, 22 - len(str(s['slo']['burn_rate_1h'])))
        + "║",
        "╠══════════════════════════════════════════════════╣",
    ]
    for hr in s["services"][:4]:
        svc = hr["service"]
        h = hr["health"]
        mark = "OK" if h.get("healthy") else "DOWN"
        line = f"  {svc['id']:12} [{mark:4}] {svc['name'][:20]}"
        lines.append(f"║{line:<50}║")
    lines.append("╚══════════════════════════════════════════════════╝")
    return "\n".join(lines)
