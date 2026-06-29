"""Canonical paths for the ARE ops platform."""
from __future__ import annotations

import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
DATA_DIR = ROOT / "data"
FIXTURES_DIR = ROOT / "fixtures"
LOGS_DIR = ROOT / "logs"
SERVICES_PATH = DATA_DIR / "services.yaml"
CONNECTORS_PATH = DATA_DIR / "connectors.yaml"
INCIDENTS_PATH = DATA_DIR / "incidents.json"
RUNS_PATH = DATA_DIR / "runs.jsonl"
POSTMORTEMS_DIR = DATA_DIR / "postmortems"
AUDIT_PATH = LOGS_DIR / "are_audit.jsonl"
DEMO_LOG = FIXTURES_DIR / "demo.log"
METRICS_FILE = FIXTURES_DIR / "metrics.json"
DEPLOY_VERSION = FIXTURES_DIR / "deploy" / "version.txt"
