"""Tests for ARE SRE layer — no LLM required."""
from __future__ import annotations

import json
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from are.sre.autonomy import AutonomyLevel, needs_approval, should_run_phase
from are.sre.runbook import load_runbook, list_workflows
from shared.sre_runner import run_workflow

AUDIT_PATH = ROOT / "logs" / "test_are_audit.jsonl"
WORKFLOWS = ROOT / "are" / "sre" / "workflows"


@pytest.fixture(autouse=True)
def _clean_audit():
    if AUDIT_PATH.exists():
        AUDIT_PATH.unlink()
    yield
    if AUDIT_PATH.exists():
        AUDIT_PATH.unlink()
    freeze = ROOT / "fixtures" / "deploy" / "release_freeze.flag"
    if freeze.exists():
        freeze.unlink()


def _collect_events(workflow_id: str, **kwargs):
    return list(
        run_workflow(
            workflow_id,
            audit_path=AUDIT_PATH,
            workflows_dir=WORKFLOWS,
            **kwargs,
        )
    )


def test_list_workflows():
    books = list_workflows(WORKFLOWS)
    ids = {b.id for b in books}
    assert "health_check" in ids
    assert "log_scan" in ids
    assert "slo_burn" in ids


def test_load_runbook_log_scan():
    book = load_runbook("log_scan", workflows_dir=WORKFLOWS)
    assert book.id == "log_scan"
    assert book.autonomy == AutonomyLevel.SUGGEST
    assert len(book.observe) == 1


def test_autonomy_gates():
    assert should_run_phase(AutonomyLevel.OBSERVE_ONLY, "observe")
    assert not should_run_phase(AutonomyLevel.OBSERVE_ONLY, "act")
    assert needs_approval(AutonomyLevel.ACT_WITH_APPROVAL, destructive=False)
    assert not needs_approval(AutonomyLevel.ACT_WITH_APPROVAL, destructive=False, auto_approve_safe=True)
    assert needs_approval(AutonomyLevel.ACT_AUTONOMOUS, destructive=True)


def test_log_scan_workflow_observe_decide():
    events = _collect_events("log_scan", autonomy=AutonomyLevel.SUGGEST, approve=lambda _p, _d: False)
    kinds = [e.kind for e in events]
    assert "workflow_start" in kinds
    assert "finished" in kinds
    step_done = [e for e in events if e.kind == "step_done" and e.phase == "decide"]
    assert step_done
    assert step_done[0].detail.get("outcome") == "errors_found"


def test_slo_burn_decision():
    events = _collect_events(
        "slo_burn",
        autonomy=AutonomyLevel.SUGGEST,
        approve=lambda _p, _d: False,
    )
    decide = [e for e in events if e.kind == "step_done" and e.phase == "decide"]
    assert decide[0].detail.get("outcome") == "budget_burning"


def test_slo_burn_destructive_requires_approval():
    events = _collect_events(
        "slo_burn",
        autonomy=AutonomyLevel.ACT_WITH_APPROVAL,
        auto_approve_safe=True,
        approve=lambda _p, _d: False,
    )
    assert any(e.kind == "approval_required" for e in events)
    assert not (ROOT / "fixtures" / "deploy" / "release_freeze.flag").exists()


def test_slo_burn_destructive_with_approval():
    events = _collect_events(
        "slo_burn",
        autonomy=AutonomyLevel.ACT_WITH_APPROVAL,
        approve=lambda _p, _d: True,
    )
    assert any(e.kind == "step_done" and e.phase == "act" for e in events)
    assert (ROOT / "fixtures" / "deploy" / "release_freeze.flag").exists()


def test_audit_log_written():
    _collect_events("log_scan", autonomy=AutonomyLevel.SUGGEST)
    assert AUDIT_PATH.exists()
    lines = AUDIT_PATH.read_text().strip().splitlines()
    assert len(lines) >= 2
    first = json.loads(lines[0])
    assert first["event"] == "workflow_start"
    assert first["workflow"] == "log_scan"


def test_health_check_without_server():
    events = _collect_events(
        "health_check",
        autonomy=AutonomyLevel.SUGGEST,
        approve=lambda _p, _d: False,
    )
    decide = [e for e in events if e.kind == "step_done" and e.phase == "decide"]
    assert decide[0].detail.get("outcome") == "unhealthy"
