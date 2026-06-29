"""Tests for ARE remote MCP + REST API."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from are.mcp_remote.app import app  # noqa: E402


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.delenv("ARE_API_KEY", raising=False)
    return TestClient(app)


@pytest.fixture
def authed_client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("ARE_API_KEY", "test-secret-key")
    c = TestClient(app)
    c.headers.update({"X-ARE-API-Key": "test-secret-key"})
    return c


def test_health(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["tools"] == 15
    assert data["mcp"]["transport"] == "sse"


def test_api_tools_list(client: TestClient) -> None:
    response = client.get("/api/v1/tools")
    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 15
    names = {t["name"] for t in data["tools"]}
    assert "are_status" in names
    assert "are_list_workflows" in names


def test_api_workflows(client: TestClient) -> None:
    response = client.get("/api/v1/workflows")
    assert response.status_code == 200
    data = response.json()
    assert data["count"] >= 6
    ids = {w["id"] for w in data["workflows"]}
    assert "health_check" in ids
    assert "log_scan" in ids


def test_api_status(client: TestClient) -> None:
    response = client.get("/api/v1/status")
    assert response.status_code == 200
    data = response.json()
    assert "services_total" in data
    assert "open_incidents" in data
    assert "workflows" in data


def test_call_are_status_tool(client: TestClient) -> None:
    response = client.post(
        "/api/v1/tools/call",
        json={"name": "are_status", "arguments": {}},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["name"] == "are_status"
    assert "services_total" in payload["result"]


def test_call_are_list_workflows(client: TestClient) -> None:
    response = client.post(
        "/api/v1/tools/call",
        json={"name": "are_list_workflows", "arguments": {}},
    )
    assert response.status_code == 200
    workflows = response.json()["result"]
    assert isinstance(workflows, list)
    assert any(w["id"] == "slo_burn" for w in workflows)


def test_unknown_tool_returns_404(client: TestClient) -> None:
    response = client.post(
        "/api/v1/tools/call",
        json={"name": "not_a_tool", "arguments": {}},
    )
    assert response.status_code == 404


def test_api_key_required_when_configured(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ARE_API_KEY", "test-secret-key")
    unauth = TestClient(app)
    assert unauth.get("/api/v1/status").status_code == 401
    assert unauth.get("/health").status_code == 200


def test_api_key_accepts_bearer(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ARE_API_KEY", "test-secret-key")
    c = TestClient(app)
    c.headers.update({"Authorization": "Bearer test-secret-key"})
    assert c.get("/api/v1/status").status_code == 200


def test_authed_client_fixture(authed_client: TestClient) -> None:
    assert authed_client.get("/api/v1/tools").status_code == 200
