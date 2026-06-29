"""MCP tool handlers — thin wrappers over existing ARE platform code."""
from __future__ import annotations

import json
from dataclasses import asdict, is_dataclass
from typing import Any

from are.platform.incidents import create_incident, list_incidents, resolve_incident
from are.platform.paths import SERVICES_PATH
from are.platform.registry import load_services
from are.platform.scheduler import run_watch_tick
from are.platform.status import platform_status
from are.sre.activities import SRE_ACTIVITIES
from are.sre.audit import read_recent
from are.sre.autonomy import AutonomyLevel
from are.sre.runbook import list_workflows, load_runbook
from shared.runner import run_stage
from shared.sre_runner import run_workflow


def _json_ready(obj: Any) -> Any:
    if is_dataclass(obj):
        return asdict(obj)
    if isinstance(obj, dict):
        return {k: _json_ready(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_ready(v) for v in obj]
    return obj


def _dump(data: Any) -> str:
    return json.dumps(_json_ready(data), indent=2, default=str)


def handle_are_status(_arguments: dict[str, Any]) -> str:
    return _dump(platform_status())


def handle_are_list_workflows(_arguments: dict[str, Any]) -> str:
    books = list_workflows()
    return _dump(
        [
            {
                "id": b.id,
                "name": b.name,
                "activity": b.activity,
                "autonomy": b.autonomy.value,
                "description": b.description,
            }
            for b in books
        ]
    )


def handle_are_run_workflow(arguments: dict[str, Any]) -> str:
    workflow = arguments.get("workflow") or arguments.get("name")
    if not workflow:
        raise ValueError("workflow is required")
    autonomy_raw = arguments.get("autonomy")
    auto_approve = bool(arguments.get("auto_approve", False))
    approve_all = bool(arguments.get("approve_all", False))

    level = AutonomyLevel.from_str(autonomy_raw) if autonomy_raw else None

    def approve_fn(_prompt: str, detail: dict[str, Any]) -> bool:
        if approve_all:
            return True
        if auto_approve and not detail.get("destructive"):
            return True
        return False

    events = list(
        run_workflow(
            str(workflow),
            autonomy=level,
            auto_approve_safe=auto_approve,
            approve=approve_fn,
        )
    )
    return _dump(
        {
            "workflow": workflow,
            "event_count": len(events),
            "finished": events[-1].kind if events else None,
            "events": [
                {
                    "kind": e.kind,
                    "phase": e.phase,
                    "step_id": e.step_id,
                    "message": e.message,
                    "passed": e.passed,
                }
                for e in events
            ],
        }
    )


def handle_are_list_incidents(arguments: dict[str, Any]) -> str:
    status = arguments.get("status")
    items = list_incidents(status=status)
    return _dump([i.to_dict() for i in items])


def handle_are_create_incident(arguments: dict[str, Any]) -> str:
    title = arguments.get("title")
    if not title:
        raise ValueError("title is required")
    inc = create_incident(
        str(title),
        severity=str(arguments.get("severity", "warning")),
        service=str(arguments.get("service", "")),
        runbook=str(arguments.get("runbook", "")),
        description=str(arguments.get("description", "")),
    )
    return _dump(inc.to_dict())


def handle_are_resolve_incident(arguments: dict[str, Any]) -> str:
    incident_id = arguments.get("incident_id")
    if not incident_id:
        raise ValueError("incident_id is required")
    inc = resolve_incident(str(incident_id))
    if not inc:
        raise ValueError(f"incident {incident_id!r} not found")
    return _dump(inc.to_dict())


def handle_are_list_services(_arguments: dict[str, Any]) -> str:
    return _dump([s.to_dict() for s in load_services()])


def handle_are_run_watch_once(arguments: dict[str, Any]) -> str:
    fire = bool(arguments.get("fire_incidents", False))
    tick = run_watch_tick(fire_incidents=fire)
    return _dump(
        {
            "timestamp": tick.timestamp,
            "services": tick.services,
            "alerts": tick.alerts,
        }
    )


def handle_are_audit_log(arguments: dict[str, Any]) -> str:
    limit = int(arguments.get("limit", 20))
    return _dump(read_recent(limit=limit))


def handle_are_run_stage(arguments: dict[str, Any]) -> str:
    stage = arguments.get("stage")
    if stage not in ("stage0", "stage1"):
        raise ValueError("stage must be stage0 or stage1")
    max_iterations = arguments.get("max_iterations")
    max_n = int(max_iterations) if max_iterations is not None else None

    events = list(run_stage(stage, max_iterations=max_n))  # type: ignore[arg-type]
    return _dump(
        {
            "stage": stage,
            "event_count": len(events),
            "events": [
                {
                    "kind": e.kind,
                    "iteration": e.iteration,
                    "message": e.message,
                    "passed": e.passed,
                }
                for e in events
            ],
        }
    )


def handle_are_autonomy_levels(_arguments: dict[str, Any]) -> str:
    levels = [
        {
            "level": level.value,
            "observe": True,
            "decide": level != AutonomyLevel.OBSERVE_ONLY,
            "act": level in (AutonomyLevel.ACT_WITH_APPROVAL, AutonomyLevel.ACT_AUTONOMOUS),
            "verify": level != AutonomyLevel.OBSERVE_ONLY,
        }
        for level in AutonomyLevel
    ]
    return _dump(
        {
            "description": (
                "ARE autonomy governance: agents may observe, decide, act, and verify "
                "at configured levels. Destructive actions require explicit approval "
                "unless auto_approve or approve_all is set."
            ),
            "levels": levels,
        }
    )


def handle_are_reliability_phases(_arguments: dict[str, Any]) -> str:
    return _dump(
        {
            "loop": "observe → decide → act → verify",
            "phases": {
                "observe": "Collect signals (metrics, logs, health probes, alerts).",
                "decide": "Evaluate signals; classify severity; choose recommendation.",
                "act": "Execute or suggest remediation with human gates when required.",
                "verify": "Run verifiers (HTTP, shell, pytest, metrics) to confirm outcome.",
            },
            "activities": {
                act.id: {
                    "name": act.name,
                    "observe": act.phases.observe,
                    "decide": act.phases.decide,
                    "act": act.phases.act,
                    "verify": act.phases.verify,
                }
                for act in SRE_ACTIVITIES.values()
            },
        }
    )


def handle_are_run_history(arguments: dict[str, Any]) -> str:
    from are.platform.runs import get_run, list_runs

    run_id = arguments.get("run_id")
    if run_id:
        run = get_run(str(run_id))
        if not run:
            raise ValueError(f"run {run_id!r} not found")
        return _dump(run.to_dict())
    limit = int(arguments.get("limit", 20))
    workflow = arguments.get("workflow")
    runs = list_runs(limit=limit, workflow=str(workflow) if workflow else None)
    return _dump([r.to_dict() for r in runs])


def handle_are_list_connectors(_arguments: dict[str, Any]) -> str:
    from are.connectors.registry import get_registry

    registry = get_registry()
    return _dump(registry.status_list())


def handle_are_trigger_webhook_test(arguments: dict[str, Any]) -> str:
    from are.connectors.registry import get_registry

    connector_id = arguments.get("connector_id", "webhook-default")
    registry = get_registry()
    result = registry.test_connector(str(connector_id))
    return _dump(
        {
            "connector_id": result.connector_id,
            "success": result.success,
            "message": result.message,
            "detail": result.detail,
        }
    )


def read_resource(uri: str) -> tuple[str, str]:
    """Return (content, mime_type) for are:// resources."""
    if uri == "are://services":
        if not SERVICES_PATH.exists():
            return "", "text/yaml"
        return SERVICES_PATH.read_text(encoding="utf-8"), "text/yaml"

    if uri == "are://audit":
        entries = read_recent(limit=50)
        return _dump(entries), "application/json"

    prefix = "are://workflows/"
    if uri.startswith(prefix):
        name = uri[len(prefix) :]
        book = load_runbook(name)
        if book.path and book.path.exists():
            return book.path.read_text(encoding="utf-8"), "text/yaml"
        raise FileNotFoundError(f"workflow {name!r} not found")

    raise ValueError(f"unknown resource URI: {uri}")


def list_resource_uris() -> list[dict[str, str]]:
    resources = [
        {"uri": "are://services", "name": "services", "description": "Service registry (services.yaml)"},
        {"uri": "are://audit", "name": "audit", "description": "Recent audit log entries"},
    ]
    for book in list_workflows():
        resources.append(
            {
                "uri": f"are://workflows/{book.id}",
                "name": f"workflow-{book.id}",
                "description": book.description or book.name,
            }
        )
    return resources


TOOL_HANDLERS: dict[str, Any] = {
    "are_status": handle_are_status,
    "are_list_workflows": handle_are_list_workflows,
    "are_run_workflow": handle_are_run_workflow,
    "are_list_incidents": handle_are_list_incidents,
    "are_create_incident": handle_are_create_incident,
    "are_resolve_incident": handle_are_resolve_incident,
    "are_list_services": handle_are_list_services,
    "are_run_watch_once": handle_are_run_watch_once,
    "are_audit_log": handle_are_audit_log,
    "are_run_stage": handle_are_run_stage,
    "are_autonomy_levels": handle_are_autonomy_levels,
    "are_reliability_phases": handle_are_reliability_phases,
    "are_run_history": handle_are_run_history,
    "are_list_connectors": handle_are_list_connectors,
    "are_trigger_webhook_test": handle_are_trigger_webhook_test,
}


def dispatch_tool(name: str, arguments: dict[str, Any] | None) -> str:
    handler = TOOL_HANDLERS.get(name)
    if handler is None:
        raise ValueError(f"unknown tool {name!r}")
    return handler(arguments or {})
