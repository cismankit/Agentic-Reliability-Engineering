"""Tests for extended REST API endpoints."""
from __future__ import annotations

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
    from are.connectors.registry import init_connectors

    init_connectors()
    with TestClient(app) as c:
        yield c


def test_metrics_endpoint(client: TestClient) -> None:
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "are_workflow_runs_total" in response.text
    assert "are_incidents_open" in response.text
    assert "are_alerts_fired_total" in response.text


def test_api_runs_list(client: TestClient) -> None:
    response = client.get("/api/v1/runs")
    assert response.status_code == 200
    data = response.json()
    assert "count" in data
    assert "runs" in data


def test_api_incidents_crud(client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    inc_path = tmp_path / "incidents.json"
    inc_path.write_text('{"incidents": []}\n', encoding="utf-8")
    monkeypatch.setattr("are.platform.incidents.INCIDENTS_PATH", inc_path)

    create = client.post(
        "/api/v1/incidents",
        json={"title": "API test incident", "severity": "warning", "service": "demo-api"},
    )
    assert create.status_code == 200
    inc_id = create.json()["id"]

    listing = client.get("/api/v1/incidents")
    assert listing.status_code == 200
    assert listing.json()["count"] >= 1

    get_one = client.get(f"/api/v1/incidents/{inc_id}")
    assert get_one.status_code == 200
    assert get_one.json()["title"] == "API test incident"

    resolved = client.post(f"/api/v1/incidents/{inc_id}/resolve")
    assert resolved.status_code == 200
    assert resolved.json()["status"] == "resolved"


def test_api_services(client: TestClient) -> None:
    response = client.get("/api/v1/services")
    assert response.status_code == 200
    data = response.json()
    assert data["count"] >= 1
    assert "health" in data["services"][0]


def test_api_alerts(client: TestClient) -> None:
    response = client.get("/api/v1/alerts")
    assert response.status_code == 200
    assert "alerts" in response.json()


def test_api_connectors(client: TestClient) -> None:
    response = client.get("/api/v1/connectors")
    assert response.status_code == 200
    data = response.json()
    assert data["count"] >= 1
    kinds = {c["kind"] for c in data["connectors"]}
    assert "webhook" in kinds


def test_api_audit(client: TestClient) -> None:
    response = client.get("/api/v1/audit?limit=5")
    assert response.status_code == 200
    assert "entries" in response.json()


def test_api_run_workflow(client: TestClient) -> None:
    response = client.post(
        "/api/v1/workflows/log_scan/run",
        json={"auto_approve": True},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["workflow"] == "log_scan"
    assert data["event_count"] > 0


def test_tool_count_is_15(client: TestClient) -> None:
    response = client.get("/health")
    assert response.json()["tools"] == 15
