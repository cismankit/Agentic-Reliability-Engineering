"""End-to-end workflow and platform integration tests."""
from __future__ import annotations

import json
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from are.platform.incidents import list_incidents
from are.platform.paths import DEPLOY_VERSION, POSTMORTEMS_DIR
from are.sre.autonomy import AutonomyLevel
from shared.sre_runner import run_workflow

AUDIT_PATH = ROOT / "logs" / "test_e2e_audit.jsonl"
WORKFLOWS = ROOT / "are" / "sre" / "workflows"
TEST_INCIDENTS = ROOT / "data" / "test_e2e_incidents.json"


@pytest.fixture(autouse=True)
def _clean_artifacts():
    for p in (AUDIT_PATH, TEST_INCIDENTS):
        if p.exists():
            p.unlink()
    freeze = ROOT / "fixtures" / "deploy" / "release_freeze.flag"
    if freeze.exists():
        freeze.unlink()
    if POSTMORTEMS_DIR.exists():
        for f in POSTMORTEMS_DIR.glob("postmortem-test*"):
            f.unlink()
    yield
    for p in (AUDIT_PATH, TEST_INCIDENTS):
        if p.exists():
            p.unlink()
    if freeze.exists():
        freeze.unlink()


def _run(wf: str, **kwargs):
    return list(
        run_workflow(
            wf,
            audit_path=AUDIT_PATH,
            workflows_dir=WORKFLOWS,
            approve=lambda _p, _d: True,
            **kwargs,
        )
    )


def test_deploy_verify_e2e():
    events = _run("deploy_verify", autonomy=AutonomyLevel.ACT_WITH_APPROVAL)
    assert any(e.kind == "finished" for e in events)
    assert DEPLOY_VERSION.exists()
    version = DEPLOY_VERSION.read_text().strip()
    assert version.startswith("demo-")


def test_postmortem_draft_e2e():
    _run("log_scan", autonomy=AutonomyLevel.SUGGEST)
    events = _run("postmortem_draft", autonomy=AutonomyLevel.ACT_WITH_APPROVAL)
    finished = [e for e in events if e.kind == "finished"]
    assert finished
    POSTMORTEMS_DIR.mkdir(parents=True, exist_ok=True)
    drafts = list(POSTMORTEMS_DIR.glob("postmortem-*.md"))
    assert drafts, "postmortem markdown should be written"


def test_slo_burn_freeze_flag():
    events = _run("slo_burn", autonomy=AutonomyLevel.ACT_WITH_APPROVAL)
    assert any(e.kind == "step_done" and e.phase == "act" for e in events)
    assert (ROOT / "fixtures" / "deploy" / "release_freeze.flag").exists()


def test_incident_triage_creates_incident(monkeypatch):
    import are.platform.incidents as inc_mod

    monkeypatch.setattr(inc_mod, "INCIDENTS_PATH", TEST_INCIDENTS)
    events = _run("incident_triage", autonomy=AutonomyLevel.ACT_WITH_APPROVAL)
    decide = [e for e in events if e.kind == "step_done" and e.phase == "decide"]
    assert decide
    assert decide[0].detail.get("outcome") in ("alert_fired", "service_down", "all_clear")
    if decide[0].detail.get("outcome") == "alert_fired":
        items = list_incidents(path=TEST_INCIDENTS)
        assert len(items) >= 1


def test_platform_integration_alert_to_triage(monkeypatch):
    import are.platform.incidents as inc_mod

    monkeypatch.setattr(inc_mod, "INCIDENTS_PATH", TEST_INCIDENTS)
    from are.platform.alerts import evaluate_log_errors, alert_to_incident

    alert = evaluate_log_errors()
    assert alert is not None
    inc = alert_to_incident(alert)
    events = _run("incident_triage", autonomy=AutonomyLevel.ACT_WITH_APPROVAL)
    assert any(e.kind == "finished" for e in events)
    resolved = inc_mod.resolve_incident(inc.id, path=TEST_INCIDENTS)
    assert resolved is not None


def test_all_workflows_parse():
    from are.sre.runbook import list_workflows

    books = list_workflows(WORKFLOWS)
    assert len(books) == 6
    for book in books:
        assert book.observe
        assert book.decide


def test_audit_trail_on_workflow():
    _run("log_scan", autonomy=AutonomyLevel.SUGGEST)
    lines = AUDIT_PATH.read_text().strip().splitlines()
    assert len(lines) >= 2
    rec = json.loads(lines[0])
    assert rec["workflow"] == "log_scan"
