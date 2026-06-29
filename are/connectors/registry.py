"""Connector registry — load from YAML and fan out platform events."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from are.connectors.base import Connector, DeliveryResult
from are.connectors.github_status import GitHubStatusConnector
from are.connectors.health_probe import HealthProbeConnector
from are.connectors.slack import SlackConnector
from are.connectors.webhook import WebhookConnector
from are.platform.events import PlatformEvent, subscribe
from are.platform.paths import CONNECTORS_PATH

_CONNECTOR_TYPES: dict[str, type[Connector]] = {
    "webhook": WebhookConnector,
    "slack": SlackConnector,
    "github_status": GitHubStatusConnector,
    "health_probe": HealthProbeConnector,
}


class ConnectorRegistry:
    def __init__(self) -> None:
        self._connectors: list[Connector] = []
        self._last_deliveries: list[DeliveryResult] = []

    @property
    def connectors(self) -> list[Connector]:
        return list(self._connectors)

    def register(self, connector: Connector) -> None:
        self._connectors.append(connector)

    def load_from_yaml(self, path: Path | None = None) -> None:
        p = path or CONNECTORS_PATH
        self._connectors.clear()
        if not p.exists():
            self._register_defaults()
            return
        data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        for item in data.get("connectors", []):
            kind = item.get("kind", "")
            cls = _CONNECTOR_TYPES.get(kind)
            if cls is None:
                continue
            self.register(cls(item.get("id", kind), config=dict(item)))

    def _register_defaults(self) -> None:
        """Register env-driven connectors when no YAML exists."""
        self.register(WebhookConnector("webhook-default", config={"enabled": True}))
        self.register(SlackConnector("slack-default", config={"enabled": True}))
        self.register(GitHubStatusConnector("github-default", config={"enabled": False}))
        self.register(HealthProbeConnector("health-probe", config={"enabled": True}))

    def handle_event(self, event: PlatformEvent) -> list[DeliveryResult]:
        results: list[DeliveryResult] = []
        for conn in self._connectors:
            if not conn.enabled or not conn.supports(event.type):
                continue
            result = conn.deliver(event)
            results.append(result)
        self._last_deliveries = results[-20:]
        return results

    def test_connector(self, connector_id: str) -> DeliveryResult:
        for conn in self._connectors:
            if conn.id == connector_id:
                result = conn.test()
                self._last_deliveries.append(result)
                return result
        return DeliveryResult(connector_id, False, "connector not found")

    def status_list(self) -> list[dict[str, Any]]:
        return [c.status() for c in self._connectors]


_registry: ConnectorRegistry | None = None
_initialized = False


def get_registry() -> ConnectorRegistry:
    global _registry
    if _registry is None:
        _registry = ConnectorRegistry()
    return _registry


def init_connectors(path: Path | None = None) -> ConnectorRegistry:
    """Load connectors and subscribe to the event bus."""
    global _initialized
    registry = get_registry()
    registry.load_from_yaml(path)
    if not _initialized:
        subscribe(registry.handle_event)
        _initialized = True
    return registry


def reset_registry() -> None:
    """Reset registry state (for tests)."""
    global _registry, _initialized
    _registry = None
    _initialized = False
