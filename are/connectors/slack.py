"""Slack incoming webhook connector."""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any

from are.connectors.base import Connector, DeliveryResult
from are.platform.events import PlatformEvent

SLACK_EVENTS = [
    "incident.created",
    "incident.resolved",
    "alert.fired",
    "workflow.completed",
    "connector.test",
]


class SlackConnector(Connector):
    kind = "slack"

    def supports(self, event_type: str) -> bool:
        events = self.config.get("events", SLACK_EVENTS)
        return event_type in events

    def _url(self) -> str:
        return str(self.config.get("url") or os.environ.get("SLACK_WEBHOOK_URL", ""))

    def _format_message(self, event: PlatformEvent) -> str:
        p = event.payload
        if event.type == "incident.created":
            return f":rotating_light: *Incident created* `{p.get('id')}` — {p.get('title')} ({p.get('severity')})"
        if event.type == "incident.resolved":
            return f":white_check_mark: *Incident resolved* `{p.get('id')}` — {p.get('title')}"
        if event.type == "alert.fired":
            return f":warning: *Alert* `{p.get('rule')}` — {p.get('message')}"
        if event.type == "workflow.completed":
            status = "passed" if p.get("passed") else "failed"
            return f":gear: *Workflow* `{p.get('workflow')}` {status} ({p.get('duration_ms', 0)}ms)"
        if event.type == "connector.test":
            return ":satellite: ARE connector test — Slack delivery OK"
        return f"ARE event `{event.type}`"

    def deliver(self, event: PlatformEvent) -> DeliveryResult:
        if not self.enabled:
            return DeliveryResult(self.id, False, "connector disabled")
        url = self._url()
        if not url:
            return DeliveryResult(self.id, False, "SLACK_WEBHOOK_URL not configured")

        text = self._format_message(event)
        body = json.dumps({"text": text}).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                return DeliveryResult(self.id, True, f"HTTP {resp.getcode()}")
        except urllib.error.HTTPError as exc:
            return DeliveryResult(self.id, False, f"HTTP {exc.code}")
        except Exception as exc:  # noqa: BLE001
            return DeliveryResult(self.id, False, str(exc))

    def status(self) -> dict[str, Any]:
        s = super().status()
        s["url_configured"] = bool(self._url())
        return s
