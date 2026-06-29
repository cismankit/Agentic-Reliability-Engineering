"""CLI smoke tests for ops platform commands."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "are", *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )


def test_ops_help():
    r = _run("ops", "--help")
    assert r.returncode == 0
    assert "status" in r.stdout
    assert "watch" in r.stdout


def test_ops_status():
    r = _run("ops", "status")
    assert r.returncode == 0
    assert "Services:" in r.stdout or "ARE Ops Platform" in r.stdout


def test_ops_status_dashboard():
    r = _run("ops", "status", "--dashboard")
    assert r.returncode == 0
    assert "ARE Ops Platform" in r.stdout


def test_ops_services_list():
    r = _run("ops", "services")
    assert r.returncode == 0
    assert "demo-api" in r.stdout


def test_ops_incidents_list():
    r = _run("ops", "incidents", "list")
    assert r.returncode == 0


def test_ops_incidents_create_and_resolve():
    create = _run("ops", "incidents", "create", "CLI test incident", "--severity", "info")
    assert create.returncode == 0
    assert "INC-" in create.stdout
    inc_id = create.stdout.strip().split()[1].rstrip(":")
    resolve = _run("ops", "incidents", "resolve", inc_id)
    assert resolve.returncode == 0
    assert "Resolved" in resolve.stdout


def test_ops_alerts():
    r = _run("ops", "alerts")
    assert r.returncode == 0


def test_ops_watch_once():
    r = _run("ops", "watch", "--once")
    assert r.returncode == 0
    assert "services" in r.stdout.lower() or "alert" in r.stdout.lower()


def test_ops_dashboard_ascii():
    r = _run("ops", "dashboard")
    assert r.returncode == 0
    assert "Dashboard" in r.stdout


def test_main_help_includes_ops():
    r = _run("--help")
    assert r.returncode == 0
    assert "ops" in r.stdout
