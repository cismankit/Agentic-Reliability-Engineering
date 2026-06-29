"""Smoke tests for the unified CLI."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_cli_help_exits_zero():
    result = subprocess.run(
        [sys.executable, "-m", "are", "--help"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "run" in result.stdout
    assert "sre" in result.stdout

    run_help = subprocess.run(
        [sys.executable, "-m", "are", "run", "--help"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert run_help.returncode == 0
    assert "stage0" in run_help.stdout
    assert "stage1" in run_help.stdout


def test_cli_status_exits_zero():
    result = subprocess.run(
        [sys.executable, "-m", "are", "status"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "AGENT_BACKEND" in result.stdout
    assert "AGENT_MODEL" in result.stdout


def test_cli_run_unknown_stage():
    result = subprocess.run(
        [sys.executable, "-m", "are", "run", "stage99"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 1
    assert "Unknown stage" in result.stderr or "Unknown stage" in result.stdout


def test_cli_sre_list():
    result = subprocess.run(
        [sys.executable, "-m", "are", "sre", "list"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "health_check" in result.stdout
    assert "log_scan" in result.stdout


def test_cli_sre_run_log_scan():
    result = subprocess.run(
        [sys.executable, "-m", "are", "sre", "run", "log_scan"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "errors_found" in result.stdout or "errors" in result.stdout.lower()
