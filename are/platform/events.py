"""Platform event bus — fans out to registered connectors."""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable

logger = logging.getLogger(__name__)

EventHandler = Callable[["PlatformEvent"], None]

_handlers: list[EventHandler] = []


@dataclass
class PlatformEvent:
    type: str
    payload: dict[str, Any] = field(default_factory=dict)
    timestamp: str = ""

    def __post_init__(self) -> None:
        if not self.timestamp:
            self.timestamp = datetime.now(timezone.utc).isoformat()


def subscribe(handler: EventHandler) -> None:
    if handler not in _handlers:
        _handlers.append(handler)


def unsubscribe(handler: EventHandler) -> None:
    if handler in _handlers:
        _handlers.remove(handler)


def emit(event_type: str, **payload: Any) -> PlatformEvent:
    """Emit a platform event to all subscribers (connectors)."""
    event = PlatformEvent(type=event_type, payload=dict(payload))
    for handler in list(_handlers):
        try:
            handler(event)
        except Exception as exc:  # noqa: BLE001
            logger.warning("event handler failed for %s: %s", event_type, exc)
    return event


def clear_handlers() -> None:
    """Remove all handlers (for tests)."""
    _handlers.clear()
