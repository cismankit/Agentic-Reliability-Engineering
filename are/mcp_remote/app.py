"""FastAPI app: remote MCP (SSE) + REST status API for ARE."""
from __future__ import annotations

import json
import os
from contextlib import asynccontextmanager
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from mcp.server import NotificationOptions
from mcp.server.models import InitializationOptions
from mcp.server.sse import SseServerTransport
from pydantic import BaseModel, Field
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import Response
from starlette.routing import Mount, Route

from are.connectors import init_connectors
from are.connectors.prometheus import get_metrics_collector
from are.connectors.registry import get_registry
from are.mcp_remote.auth import require_api_key
from are.mcp_server.handlers import dispatch_tool
from are.mcp_server.server import (
    SERVER_NAME,
    SERVER_VERSION,
    TOOL_DEFINITIONS,
    create_server,
)
from are.platform.alerts import evaluate_all
from are.platform.incidents import create_incident, get_incident, list_incidents, resolve_incident
from are.platform.registry import load_services
from are.platform.runs import get_run, list_runs
from are.platform.status import platform_status
from are.sre.autonomy import AutonomyLevel
from are.sre.runbook import list_workflows
from shared.sre_runner import run_workflow

MCP_SSE_PATH = "/mcp/sse"
MCP_MESSAGES_PATH = "/mcp/messages/"

_mcp_server = create_server()
_sse_transport = SseServerTransport(MCP_MESSAGES_PATH)


async def _handle_sse(scope, receive, send) -> None:
    async with _sse_transport.connect_sse(scope, receive, send) as streams:
        await _mcp_server.run(
            streams[0],
            streams[1],
            InitializationOptions(
                server_name=SERVER_NAME,
                server_version=SERVER_VERSION,
                capabilities=_mcp_server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )


async def _sse_endpoint(request: Request) -> Response:
    await _handle_sse(request.scope, request.receive, request._send)  # type: ignore[reportPrivateUsage]
    return Response()


def _build_mcp_starlette() -> Starlette:
    return Starlette(
        routes=[
            Route(MCP_SSE_PATH, endpoint=_sse_endpoint, methods=["GET"]),
            Mount(MCP_MESSAGES_PATH, app=_sse_transport.handle_post_message),
        ]
    )


def _tool_catalog() -> list[dict[str, Any]]:
    return [
        {
            "name": tool.name,
            "description": tool.description or "",
            "input_schema": tool.inputSchema,
        }
        for tool in TOOL_DEFINITIONS
    ]


def _workflows_payload() -> list[dict[str, Any]]:
    return [
        {
            "id": book.id,
            "name": book.name,
            "activity": book.activity,
            "autonomy": book.autonomy.value,
            "description": book.description,
        }
        for book in list_workflows()
    ]


class ToolCallRequest(BaseModel):
    name: str
    arguments: dict[str, Any] = Field(default_factory=dict)


class IncidentCreateRequest(BaseModel):
    title: str
    severity: str = "warning"
    service: str = ""
    runbook: str = ""
    description: str = ""


class WorkflowRunRequest(BaseModel):
    autonomy: str | None = None
    auto_approve: bool = False
    approve_all: bool = False


class ConnectorTestRequest(BaseModel):
    connector_id: str


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_connectors()
    yield


app = FastAPI(
    title="ARE Remote API",
    description="Agentic Reliability Engineering — remote MCP and platform REST API",
    version=SERVER_VERSION,
    lifespan=lifespan,
)

_cors_origins = os.environ.get(
    "ARE_CORS_ORIGINS",
    "http://localhost:3000,http://127.0.0.1:3000",
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in _cors_origins if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/mcp", _build_mcp_starlette())


@app.get("/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "service": "are-remote",
        "version": SERVER_VERSION,
        "tools": len(TOOL_DEFINITIONS),
        "mcp": {
            "transport": "sse",
            "sse_url": MCP_SSE_PATH,
            "messages_url": MCP_MESSAGES_PATH,
        },
    }


@app.get("/metrics")
def metrics() -> PlainTextResponse:
    return PlainTextResponse(get_metrics_collector().render(), media_type="text/plain; version=0.0.4")


@app.get("/api/v1/status")
def api_status(_: None = Depends(require_api_key)) -> dict[str, Any]:
    return platform_status()


@app.get("/api/v1/workflows")
def api_workflows(_: None = Depends(require_api_key)) -> dict[str, Any]:
    workflows = _workflows_payload()
    return {"count": len(workflows), "workflows": workflows}


@app.get("/api/v1/tools")
def api_tools(_: None = Depends(require_api_key)) -> dict[str, Any]:
    tools = _tool_catalog()
    return {"count": len(tools), "tools": tools}


@app.post("/api/v1/tools/call")
def api_tool_call(body: ToolCallRequest, _: None = Depends(require_api_key)) -> dict[str, Any]:
    valid_names = {t.name for t in TOOL_DEFINITIONS}
    if body.name not in valid_names:
        raise HTTPException(status_code=404, detail=f"Unknown tool: {body.name}")
    try:
        result_text = dispatch_tool(body.name, body.arguments)
        try:
            result = json.loads(result_text)
        except json.JSONDecodeError:
            result = result_text
        return {"name": body.name, "result": result}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/v1/incidents")
def api_list_incidents(
    status: str | None = Query(None),
    _: None = Depends(require_api_key),
) -> dict[str, Any]:
    items = [i.to_dict() for i in list_incidents(status=status)]
    return {"count": len(items), "incidents": items}


@app.post("/api/v1/incidents")
def api_create_incident(
    body: IncidentCreateRequest,
    _: None = Depends(require_api_key),
) -> dict[str, Any]:
    inc = create_incident(
        body.title,
        severity=body.severity,
        service=body.service,
        runbook=body.runbook,
        description=body.description,
    )
    return inc.to_dict()


@app.get("/api/v1/incidents/{incident_id}")
def api_get_incident(incident_id: str, _: None = Depends(require_api_key)) -> dict[str, Any]:
    inc = get_incident(incident_id)
    if not inc:
        raise HTTPException(status_code=404, detail=f"Incident {incident_id} not found")
    return inc.to_dict()


@app.post("/api/v1/incidents/{incident_id}/resolve")
def api_resolve_incident(incident_id: str, _: None = Depends(require_api_key)) -> dict[str, Any]:
    inc = resolve_incident(incident_id)
    if not inc:
        raise HTTPException(status_code=404, detail=f"Incident {incident_id} not found")
    return inc.to_dict()


@app.get("/api/v1/services")
def api_list_services(_: None = Depends(require_api_key)) -> dict[str, Any]:
    from are.platform.registry import check_service_health

    services = []
    for svc in load_services():
        services.append({"service": svc.to_dict(), "health": check_service_health(svc)})
    return {"count": len(services), "services": services}


@app.get("/api/v1/alerts")
def api_alerts(
    emit: bool = Query(False, description="Emit alert.fired events to connectors"),
    _: None = Depends(require_api_key),
) -> dict[str, Any]:
    alerts = [a.to_dict() for a in evaluate_all(emit_events=emit)]
    return {"count": len(alerts), "alerts": alerts}


@app.get("/api/v1/runs")
def api_list_runs(
    limit: int = Query(50, ge=1, le=500),
    workflow: str | None = Query(None),
    _: None = Depends(require_api_key),
) -> dict[str, Any]:
    runs = [r.to_dict() for r in list_runs(limit=limit, workflow=workflow)]
    return {"count": len(runs), "runs": runs}


@app.get("/api/v1/runs/{run_id}")
def api_get_run(run_id: str, _: None = Depends(require_api_key)) -> dict[str, Any]:
    run = get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail=f"Run {run_id} not found")
    return run.to_dict()


@app.post("/api/v1/workflows/{name}/run")
def api_run_workflow(
    name: str,
    body: WorkflowRunRequest | None = None,
    _: None = Depends(require_api_key),
) -> dict[str, Any]:
    body = body or WorkflowRunRequest()
    level = AutonomyLevel.from_str(body.autonomy) if body.autonomy else None

    def approve_fn(_prompt: str, detail: dict[str, Any]) -> bool:
        if body.approve_all:
            return True
        if body.auto_approve and not detail.get("destructive"):
            return True
        return False

    try:
        events = list(
            run_workflow(
                name,
                autonomy=level,
                auto_approve_safe=body.auto_approve,
                approve=approve_fn,
            )
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "workflow": name,
        "event_count": len(events),
        "finished": events[-1].kind if events else None,
        "passed": events[-1].passed if events else None,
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


@app.get("/api/v1/connectors")
def api_connectors(_: None = Depends(require_api_key)) -> dict[str, Any]:
    registry = get_registry()
    if not registry.connectors:
        init_connectors()
        registry = get_registry()
    connectors = registry.status_list()
    return {"count": len(connectors), "connectors": connectors}


@app.post("/api/v1/connectors/test")
def api_test_connector(
    body: ConnectorTestRequest,
    _: None = Depends(require_api_key),
) -> dict[str, Any]:
    registry = get_registry()
    result = registry.test_connector(body.connector_id)
    return {
        "connector_id": result.connector_id,
        "success": result.success,
        "message": result.message,
        "detail": result.detail,
    }


@app.get("/api/v1/audit")
def api_audit(
    limit: int = Query(50, ge=1, le=500),
    q: str | None = Query(None, description="Search filter"),
    _: None = Depends(require_api_key),
) -> dict[str, Any]:
    from are.sre.audit import read_recent

    entries = read_recent(limit=limit)
    if q:
        needle = q.lower()
        entries = [
            e
            for e in entries
            if needle in json.dumps(e, default=str).lower()
        ]
    return {"count": len(entries), "entries": entries}
