"""Prometheus metrics export for ARE platform."""
from __future__ import annotations

from are.platform.incidents import open_count
from are.platform.runs import count_runs
from are.sre.audit import read_recent


class MetricsCollector:
    """In-memory counters augmented with platform state."""

    def __init__(self) -> None:
        self.workflow_runs = 0
        self.alerts_fired = 0

    def inc_workflow_run(self) -> None:
        self.workflow_runs += 1

    def inc_alert_fired(self, count: int = 1) -> None:
        self.alerts_fired += count

    def render(self) -> str:
        incidents_open = open_count()
        total_runs = count_runs()
        lines = [
            "# HELP are_workflow_runs_total Total workflow runs recorded",
            "# TYPE are_workflow_runs_total counter",
            f"are_workflow_runs_total {max(self.workflow_runs, total_runs)}",
            "# HELP are_incidents_open Current open incidents",
            "# TYPE are_incidents_open gauge",
            f"are_incidents_open {incidents_open}",
            "# HELP are_alerts_fired_total Total alerts fired via event bus",
            "# TYPE are_alerts_fired_total counter",
            f"are_alerts_fired_total {self.alerts_fired}",
            "# HELP are_audit_entries_recent Recent audit entries (sample)",
            "# TYPE are_audit_entries_recent gauge",
            f"are_audit_entries_recent {len(read_recent(limit=100))}",
        ]
        return "\n".join(lines) + "\n"


_collector = MetricsCollector()


def get_metrics_collector() -> MetricsCollector:
    return _collector
