"""Outbound webhook connector — POST events to configured URLs."""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any

from are.connectors.base import Connector, DeliveryResult
from are.platform.events import PlatformEvent

DEFAULT_EVENTS = [
    "incident.created",
    "incident.resolved",
    "alert.fired",
    "workflow.completed",
    "connector.test",
]


class WebhookConnector(Connector):
    kind = "webhook"

    def supports(self, event_type: str) -> bool:
        events = self.config.get("events", DEFAULT_EVENTS)
        return event_type in events

    def _url(self) -> str:
        return str(self.config.get("url") or os.environ.get("WEBHOOK_URL", ""))

    def deliver(self, event: PlatformEvent) -> DeliveryResult:
        if not self.enabled:
            return DeliveryResult(self.id, False, "connector disabled")
        url = self._url()
        if not url:
            return DeliveryResult(self.id, False, "no webhook URL configured")

        body = json.dumps(
            {"type": event.type, "timestamp": event.timestamp, "payload": event.payload}
        ).encode("utf-8")
        headers = {"Content-Type": "application/json", "User-Agent": "ARE-Connector/1.0"}
        for key, value in (self.config.get("headers") or {}).items():
            headers[str(key)] = str(value)

        req = urllib.request.Request(url, data=body, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=float(self.config.get("timeout", 5))) as resp:
                code = resp.getcode()
                return DeliveryResult(
                    self.id,
                    200 <= code < 300,
                    f"HTTP {code}",
                    {"status_code": code},
                )
        except urllib.error.HTTPError as exc:
            return DeliveryResult(
                self.id,
                False,
                f"HTTP {exc.code}",
                {"status_code": exc.code, "error": str(exc)},
            )
        except Exception as exc:  # noqa: BLE001
            return DeliveryResult(self.id, False, str(exc))

    def status(self) -> dict[str, Any]:
        s = super().status()
        s["url_configured"] = bool(self._url())
        s["events"] = self.config.get("events", DEFAULT_EVENTS)
        return s
