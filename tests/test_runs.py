"""Tests for workflow run history persistence."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from are.platform.runs import count_runs, get_run, list_runs, record_run


@pytest.fixture
def runs_file(tmp_path: Path):
    path = tmp_path / "runs.jsonl"
    return path


def test_record_and_list_runs(runs_file: Path) -> None:
    run = record_run(
        "log_scan",
        autonomy="act-with-approval",
        passed=True,
        duration_ms=150,
        path=runs_file,
    )
    assert run.id.startswith("RUN-")
    assert run.workflow == "log_scan"
    assert count_runs(runs_file) == 1

    runs = list_runs(limit=10, path=runs_file)
    assert len(runs) == 1
    assert runs[0].passed is True


def test_get_run_by_id(runs_file: Path) -> None:
    run = record_run("health_check", autonomy="suggest", path=runs_file)
    fetched = get_run(run.id, path=runs_file)
    assert fetched is not None
    assert fetched.workflow == "health_check"


def test_filter_by_workflow(runs_file: Path) -> None:
    record_run("log_scan", autonomy="suggest", path=runs_file)
    record_run("slo_burn", autonomy="suggest", path=runs_file)
    runs = list_runs(workflow="log_scan", path=runs_file)
    assert len(runs) == 1
    assert runs[0].workflow == "log_scan"
