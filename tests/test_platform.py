"""Tests for ARE ops platform — no LLM required."""
from __future__ import annotations

import json
import pathlib
import sys

import pytest
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from are.platform.alerts import evaluate_all, evaluate_log_errors, evaluate_slo_burn
from are.platform.deploy import current_version, simulate_deploy
from are.platform.incidents import create_incident, list_incidents, resolve_incident
from are.platform.postmortem import generate_postmortem_draft
from are.platform.registry import Service, check_service_health, load_services, register_service
from are.platform.scheduler import run_watch_tick
from are.platform.status import ascii_dashboard, platform_status

TEST_INCIDENTS = ROOT / "data" / "test_incidents.json"
TEST_SERVICES = ROOT / "data" / "test_services.yaml"
TEST_POSTMORTEMS = ROOT / "data" / "test_postmortems"


@pytest.fixture(autouse=True)
def _clean_test_stores():
    for p in (TEST_INCIDENTS, TEST_SERVICES):
        if p.exists():
            p.unlink()
    if TEST_POSTMORTEMS.exists():
        for f in TEST_POSTMORTEMS.glob("*"):
            f.unlink()
    yield
    for p in (TEST_INCIDENTS, TEST_SERVICES):
        if p.exists():
            p.unlink()
    freeze = ROOT / "fixtures" / "deploy" / "release_freeze.flag"
    if freeze.exists():
        freeze.unlink()


def test_load_services():
    services = load_services(ROOT / "data" / "services.yaml")
    assert any(s.id == "demo-api" for s in services)


def test_register_service():
    svc = register_service(
        Service(id="test-svc", name="Test", health_url="http://localhost:1/health"),
        path=TEST_SERVICES,
    )
    assert svc.id == "test-svc"
    loaded = load_services(TEST_SERVICES)
    assert len(loaded) == 1


def test_check_service_health_unreachable():
    svc = Service(id="x", name="X", health_url="http://127.0.0.1:1/nope")
    result = check_service_health(svc, timeout=0.5)
    assert result["healthy"] is False


def test_incident_crud():
    inc = create_incident("Test outage", severity="critical", service="demo-api", path=TEST_INCIDENTS)
    assert inc.id.startswith("INC-")
    assert inc.status == "open"
    items = list_incidents(path=TEST_INCIDENTS)
    assert len(items) == 1
    resolved = resolve_incident(inc.id, path=TEST_INCIDENTS)
    assert resolved is not None
    assert resolved.status == "resolved"


def test_incident_ids_increment():
    a = create_incident("A", path=TEST_INCIDENTS)
    b = create_incident("B", path=TEST_INCIDENTS)
    assert a.id != b.id


def test_evaluate_slo_burn_alert():
    alert = evaluate_slo_burn(ROOT / "fixtures" / "metrics.json")
    assert alert is not None
    assert alert.rule == "slo_burn_high"
    assert alert.severity == "critical"


def test_evaluate_log_errors_alert():
    alert = evaluate_log_errors(ROOT / "fixtures" / "demo.log")
    assert alert is not None
    assert "connection_timeout" in alert.metadata.get("patterns", [])


def test_evaluate_all_returns_alerts():
    alerts = evaluate_all()
    assert len(alerts) >= 2  # slo + log (health may vary)


def test_alert_to_incident_flow():
    from are.platform.alerts import alert_to_incident

    alert = evaluate_log_errors(ROOT / "fixtures" / "demo.log")
    assert alert is not None
    inc = alert_to_incident(alert)
    assert inc.alert_id == alert.id
    assert inc.runbook == "log_scan"


def test_simulate_deploy():
    info = simulate_deploy("test-v1")
    assert info["version"] == "test-v1"
    assert current_version() == "test-v1"


def test_generate_postmortem_draft():
    create_incident("PM test", severity="warning", path=TEST_INCIDENTS)
    path, content = generate_postmortem_draft(output_dir=TEST_POSTMORTEMS)
    assert pathlib.Path(path).exists()
    assert "# Postmortem:" in content
    assert "Timeline" in content


def test_platform_status_shape():
    status = platform_status()
    assert "services_total" in status
    assert "slo" in status
    assert "open_incidents" in status


def test_ascii_dashboard():
    text = ascii_dashboard()
    assert "ARE Ops Platform" in text
    assert "Services:" in text


def test_watch_tick():
    tick = run_watch_tick()
    assert tick.timestamp
    assert isinstance(tick.services, list)


def test_services_yaml_valid():
    data = yaml.safe_load((ROOT / "data" / "services.yaml").read_text())
    assert "services" in data
    assert len(data["services"]) >= 1


def test_incidents_json_valid():
    data = json.loads((ROOT / "data" / "incidents.json").read_text())
    assert "incidents" in data
