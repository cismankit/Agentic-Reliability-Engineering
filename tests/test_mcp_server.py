"""Tests for ARE MCP server — no LLM required."""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from are.mcp_server.handlers import dispatch_tool, list_resource_uris, read_resource
from are.mcp_server.server import TOOL_DEFINITIONS, create_server, list_tools_sync


def test_tool_definitions_count():
    tools = list_tools_sync()
    assert len(tools) == 15
    names = {t.name for t in tools}
    assert "are_status" in names
    assert "are_list_workflows" in names
    assert "are_run_workflow" in names


def test_create_server_registers_handlers():
    server = create_server()
    assert server is not None


def test_dispatch_are_status():
    result = dispatch_tool("are_status", {})
    data = json.loads(result)
    assert "services_total" in data
    assert "open_incidents" in data


def test_dispatch_are_list_workflows():
    result = dispatch_tool("are_list_workflows", {})
    workflows = json.loads(result)
    assert isinstance(workflows, list)
    ids = {w["id"] for w in workflows}
    assert "health_check" in ids
    assert "log_scan" in ids


def test_dispatch_are_autonomy_levels():
    result = dispatch_tool("are_autonomy_levels", {})
    data = json.loads(result)
    assert "levels" in data
    assert len(data["levels"]) == 4


def test_dispatch_are_reliability_phases():
    result = dispatch_tool("are_reliability_phases", {})
    data = json.loads(result)
    assert data["loop"] == "observe → decide → act → verify"
    assert "activities" in data


def test_dispatch_are_audit_log():
    result = dispatch_tool("are_audit_log", {"limit": 5})
    entries = json.loads(result)
    assert isinstance(entries, list)


def test_list_resource_uris():
    resources = list_resource_uris()
    uris = {r["uri"] for r in resources}
    assert "are://services" in uris
    assert "are://audit" in uris
    assert any(u.startswith("are://workflows/") for u in uris)


def test_read_resource_services():
    content, mime = read_resource("are://services")
    assert mime == "text/yaml"
    assert "services" in content or content == ""


def test_read_resource_workflow():
    content, mime = read_resource("are://workflows/log_scan")
    assert mime == "text/yaml"
    assert "log_scan" in content


def test_tool_definitions_match_handlers():
    handler_names = {
        "are_status",
        "are_list_workflows",
        "are_run_workflow",
        "are_list_incidents",
        "are_create_incident",
        "are_resolve_incident",
        "are_list_services",
        "are_run_watch_once",
        "are_audit_log",
        "are_run_stage",
        "are_autonomy_levels",
        "are_reliability_phases",
        "are_run_history",
        "are_list_connectors",
        "are_trigger_webhook_test",
    }
    tool_names = {t.name for t in TOOL_DEFINITIONS}
    assert tool_names == handler_names
