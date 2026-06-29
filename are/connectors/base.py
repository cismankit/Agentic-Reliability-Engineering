"""Base connector interface."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

from are.platform.events import PlatformEvent


@dataclass
class DeliveryResult:
    connector_id: str
    success: bool
    message: str = ""
    detail: dict[str, Any] = field(default_factory=dict)


class Connector(ABC):
    """Deliver platform events to an external system."""

    def __init__(self, connector_id: str, config: dict[str, Any] | None = None) -> None:
        self.id = connector_id
        self.config = config or {}

    @property
    @abstractmethod
    def kind(self) -> str:
        """Connector type identifier (webhook, slack, github_status, health_probe)."""

    @property
    def enabled(self) -> bool:
        return bool(self.config.get("enabled", True))

    @abstractmethod
    def supports(self, event_type: str) -> bool:
        """Return True if this connector handles the given event type."""

    @abstractmethod
    def deliver(self, event: PlatformEvent) -> DeliveryResult:
        """Deliver event to external system."""

    def status(self) -> dict[str, Any]:
        """Return connector status for API/UI."""
        return {
            "id": self.id,
            "kind": self.kind,
            "enabled": self.enabled,
            "config_keys": [k for k in self.config if k not in ("secret", "token")],
        }

    def test(self) -> DeliveryResult:
        """Send a test ping."""
        from are.platform.events import PlatformEvent

        return self.deliver(
            PlatformEvent(
                type="connector.test",
                payload={"message": "ARE connector test ping"},
            )
        )
