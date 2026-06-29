"""Tests for ARE connector layer and event bus."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from are.connectors.registry import ConnectorRegistry, reset_registry
from are.connectors.webhook import WebhookConnector
from are.platform.events import PlatformEvent, clear_handlers, emit, subscribe


@pytest.fixture(autouse=True)
def _clean_connectors():
    clear_handlers()
    reset_registry()
    yield
    clear_handlers()
    reset_registry()


def test_event_bus_delivers_to_subscriber():
    received: list[PlatformEvent] = []

    def handler(event: PlatformEvent) -> None:
        received.append(event)

    subscribe(handler)
    emit("incident.created", id="INC-001", title="Test")
    assert len(received) == 1
    assert received[0].type == "incident.created"
    assert received[0].payload["id"] == "INC-001"


def test_webhook_connector_posts_json():
    conn = WebhookConnector("test-webhook", config={"url": "http://example.com/hook", "enabled": True})
    event = PlatformEvent(type="connector.test", payload={"message": "ping"})

    mock_resp = MagicMock()
    mock_resp.__enter__ = MagicMock(return_value=mock_resp)
    mock_resp.__exit__ = MagicMock(return_value=False)
    mock_resp.getcode.return_value = 200

    with patch("urllib.request.urlopen", return_value=mock_resp) as mock_open:
        result = conn.deliver(event)

    assert result.success is True
    call_args = mock_open.call_args[0][0]
    body = json.loads(call_args.data.decode())
    assert body["type"] == "connector.test"


def test_webhook_skips_when_no_url():
    conn = WebhookConnector("test-webhook", config={"enabled": True})
    result = conn.deliver(PlatformEvent(type="connector.test", payload={}))
    assert result.success is False
    assert "no webhook URL" in result.message


def test_registry_fans_out_events():
    registry = ConnectorRegistry()
    mock_conn = MagicMock()
    mock_conn.enabled = True
    mock_conn.supports.return_value = True
    mock_conn.deliver.return_value = MagicMock(success=True, connector_id="mock", message="ok", detail={})
    mock_conn.id = "mock"
    registry.register(mock_conn)

    subscribe(registry.handle_event)
    emit("alert.fired", rule="test", message="alert msg")
    mock_conn.deliver.assert_called_once()


def test_registry_test_connector():
    registry = ConnectorRegistry()
    conn = WebhookConnector("wh", config={"enabled": True})
    registry.register(conn)
    result = registry.test_connector("wh")
    assert result.connector_id == "wh"
    assert result.success is False  # no URL configured
