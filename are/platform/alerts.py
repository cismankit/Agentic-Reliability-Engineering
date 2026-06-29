"""Alert engine — evaluate rules against metrics/logs/health, fire alerts."""
from __future__ import annotations

import json
import re
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from are.platform.incidents import create_incident
from are.platform.paths import DEMO_LOG, METRICS_FILE
from are.platform.registry import check_service_health, load_services


@dataclass
class Alert:
    id: str
    rule: str
    severity: str
    message: str
    service: str = ""
    fired_at: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "rule": self.rule,
            "severity": self.severity,
            "message": self.message,
            "service": self.service,
            "fired_at": self.fired_at,
            "metadata": self.metadata,
        }


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _new_alert_id() -> str:
    return f"ALT-{uuid.uuid4().hex[:8]}"


def evaluate_slo_burn(metrics_path=None) -> Alert | None:
    path = metrics_path or METRICS_FILE
    if not path.exists():
        return None
    metrics = json.loads(path.read_text(encoding="utf-8"))
    burn = float(metrics.get("burn_rate_1h", 0))
    budget = float(metrics.get("error_budget_remaining_pct", 100))
    if burn >= 2.0:
        return Alert(
            id=_new_alert_id(),
            rule="slo_burn_high",
            severity="critical",
            message=f"1h burn rate {burn}x exceeds threshold (budget {budget}% remaining)",
            service="demo-api",
            fired_at=_now_iso(),
            metadata={"burn_rate_1h": burn, "error_budget_remaining_pct": budget},
        )
    if budget < 10:
        return Alert(
            id=_new_alert_id(),
            rule="slo_budget_low",
            severity="warning",
            message=f"Error budget at {budget}% — below 10% floor",
            service="demo-api",
            fired_at=_now_iso(),
            metadata={"error_budget_remaining_pct": budget},
        )
    return None


def evaluate_log_errors(log_path=None) -> Alert | None:
    path = log_path or DEMO_LOG
    if not path.exists():
        return None
    content = path.read_text(encoding="utf-8")
    patterns = [
        ("connection_timeout", r"ConnectionTimeout|timeout waiting"),
        ("http_5xx", r"HTTP/1\.1 5\d\d"),
        ("oom", r"OutOfMemoryError|OOM"),
    ]
    hits = [name for name, pat in patterns if re.search(pat, content, re.MULTILINE)]
    if not hits:
        return None
    return Alert(
        id=_new_alert_id(),
        rule="log_errors",
        severity="warning",
        message=f"Error patterns in log: {', '.join(hits)}",
        service="demo-api",
        fired_at=_now_iso(),
        metadata={"patterns": hits},
    )


def evaluate_health_alerts() -> list[Alert]:
    alerts: list[Alert] = []
    for svc in load_services():
        result = check_service_health(svc)
        if not result.get("healthy"):
            alerts.append(
                Alert(
                    id=_new_alert_id(),
                    rule="health_check_failed",
                    severity="critical",
                    message=f"{svc.name} unhealthy (code {result.get('status_code', 0)})",
                    service=svc.id,
                    fired_at=_now_iso(),
                    metadata=result,
                )
            )
    return alerts


def evaluate_all(*, emit_events: bool = False) -> list[Alert]:
    """Run all alert rules; return fired alerts (does not dedupe)."""
    alerts: list[Alert] = []
    for fn in (evaluate_slo_burn, evaluate_log_errors):
        alert = fn()
        if alert:
            alerts.append(alert)
    alerts.extend(evaluate_health_alerts())
    if emit_events and alerts:
        try:
            from are.connectors.prometheus import get_metrics_collector
            from are.platform.events import emit

            get_metrics_collector().inc_alert_fired(len(alerts))
            for alert in alerts:
                emit("alert.fired", **alert.to_dict())
        except Exception:  # noqa: BLE001
            pass
    return alerts


def alert_to_incident(alert: Alert, *, runbook: str = "") -> Any:
    """Create an incident from a fired alert."""
    rb = runbook or _suggest_runbook(alert.rule)
    return create_incident(
        title=alert.message[:120],
        severity=alert.severity,
        service=alert.service,
        description=alert.message,
        runbook=rb,
        alert_id=alert.id,
        metadata={"alert": alert.to_dict()},
    )


def _suggest_runbook(rule: str) -> str:
    mapping = {
        "health_check_failed": "health_check",
        "log_errors": "log_scan",
        "slo_burn_high": "slo_burn",
        "slo_budget_low": "slo_burn",
    }
    return mapping.get(rule, "incident_triage")
