"""MCP stdio server for Agentic Reliability Engineering (ARE)."""
from __future__ import annotations

import asyncio
from typing import Any

import mcp.types as types
from mcp.server import NotificationOptions, Server
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server
from pydantic import AnyUrl

from are.mcp_server.handlers import (
    TOOL_HANDLERS,
    dispatch_tool,
    list_resource_uris,
    read_resource,
)

SERVER_NAME = "are"
SERVER_VERSION = "0.1.0"

TOOL_DEFINITIONS: list[types.Tool] = [
    types.Tool(
        name="are_status",
        description="Platform overview: services health, open incidents, alerts, SLO budget.",
        inputSchema={"type": "object", "properties": {}},
    ),
    types.Tool(
        name="are_list_workflows",
        description="List reliability workflows in the ARE catalog (YAML observe→decide→act→verify).",
        inputSchema={"type": "object", "properties": {}},
    ),
    types.Tool(
        name="are_run_workflow",
        description="Run a reliability workflow by name with autonomy level and approval flags.",
        inputSchema={
            "type": "object",
            "properties": {
                "workflow": {"type": "string", "description": "Workflow id (e.g. health_check, log_scan)"},
                "autonomy": {
                    "type": "string",
                    "description": "observe-only | suggest | act-with-approval | act-autonomous",
                },
                "auto_approve": {
                    "type": "boolean",
                    "description": "Auto-approve non-destructive act steps",
                    "default": False,
                },
                "approve_all": {
                    "type": "boolean",
                    "description": "Auto-approve all steps including destructive",
                    "default": False,
                },
            },
            "required": ["workflow"],
        },
    ),
    types.Tool(
        name="are_list_incidents",
        description="List incidents from the ops platform store.",
        inputSchema={
            "type": "object",
            "properties": {
                "status": {"type": "string", "description": "Filter by status (e.g. open, resolved)"},
            },
        },
    ),
    types.Tool(
        name="are_create_incident",
        description="Create a new incident.",
        inputSchema={
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "severity": {"type": "string", "default": "warning"},
                "service": {"type": "string"},
                "runbook": {"type": "string"},
                "description": {"type": "string"},
            },
            "required": ["title"],
        },
    ),
    types.Tool(
        name="are_resolve_incident",
        description="Resolve an incident by id.",
        inputSchema={
            "type": "object",
            "properties": {"incident_id": {"type": "string"}},
            "required": ["incident_id"],
        },
    ),
    types.Tool(
        name="are_list_services",
        description="List registered services from the service registry.",
        inputSchema={"type": "object", "properties": {}},
    ),
    types.Tool(
        name="are_run_watch_once",
        description="Run a single health watch tick (probe services, evaluate alerts).",
        inputSchema={
            "type": "object",
            "properties": {
                "fire_incidents": {
                    "type": "boolean",
                    "description": "Create incidents from fired alerts",
                    "default": False,
                },
            },
        },
    ),
    types.Tool(
        name="are_audit_log",
        description="Recent audit log entries from reliability workflows and ops watch.",
        inputSchema={
            "type": "object",
            "properties": {
                "limit": {"type": "integer", "default": 20, "description": "Max entries to return"},
            },
        },
    ),
    types.Tool(
        name="are_run_stage",
        description=(
            "Run a coding agent loop (stage0 bare loop or stage1 with test verifier). "
            "Requires configured LLM backend."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "stage": {"type": "string", "enum": ["stage0", "stage1"]},
                "max_iterations": {"type": "integer", "description": "Override iteration cap"},
            },
            "required": ["stage"],
        },
    ),
    types.Tool(
        name="are_autonomy_levels",
        description="Explain ARE autonomy governance levels and which phases each allows.",
        inputSchema={"type": "object", "properties": {}},
    ),
    types.Tool(
        name="are_reliability_phases",
        description="Explain observe→decide→act→verify and map SRE activities to ARE phases.",
        inputSchema={"type": "object", "properties": {}},
    ),
    types.Tool(
        name="are_run_history",
        description="List or fetch workflow run history from runs.jsonl.",
        inputSchema={
            "type": "object",
            "properties": {
                "run_id": {"type": "string", "description": "Fetch single run by id"},
                "limit": {"type": "integer", "default": 20},
                "workflow": {"type": "string", "description": "Filter by workflow id"},
            },
        },
    ),
    types.Tool(
        name="are_list_connectors",
        description="List configured connectors and their status.",
        inputSchema={"type": "object", "properties": {}},
    ),
    types.Tool(
        name="are_trigger_webhook_test",
        description="Send a test ping through a connector (default: webhook-default).",
        inputSchema={
            "type": "object",
            "properties": {
                "connector_id": {"type": "string", "default": "webhook-default"},
            },
        },
    ),
]


def create_server() -> Server:
    """Build and register handlers on the MCP Server instance."""
    server = Server(SERVER_NAME)

    @server.list_tools()
    async def handle_list_tools() -> list[types.Tool]:
        return TOOL_DEFINITIONS

    @server.call_tool()
    async def handle_call_tool(name: str, arguments: dict[str, Any] | None) -> list[types.TextContent]:
        if name not in TOOL_HANDLERS:
            raise ValueError(f"unknown tool {name!r}")
        try:
            result = await asyncio.to_thread(dispatch_tool, name, arguments)
        except Exception as exc:
            result = f'{{"error": {repr(str(exc))}}}'
        return [types.TextContent(type="text", text=result)]

    @server.list_resources()
    async def handle_list_resources() -> list[types.Resource]:
        return [
            types.Resource(
                uri=AnyUrl(item["uri"]),
                name=item["name"],
                description=item["description"],
                mimeType="text/yaml" if "workflows" in item["uri"] or item["uri"] == "are://services" else "application/json",
            )
            for item in list_resource_uris()
        ]

    @server.read_resource()
    async def handle_read_resource(uri: AnyUrl) -> str:
        content, _mime = await asyncio.to_thread(read_resource, str(uri))
        return content

    @server.list_prompts()
    async def handle_list_prompts() -> list[types.Prompt]:
        return [
            types.Prompt(
                name="reliability_triage",
                description="Incident triage template with ARE observe→decide→act→verify context.",
                arguments=[
                    types.PromptArgument(
                        name="symptoms",
                        description="Observed symptoms, alerts, or error messages",
                        required=True,
                    ),
                    types.PromptArgument(
                        name="service",
                        description="Affected service id or name",
                        required=False,
                    ),
                ],
            )
        ]

    @server.get_prompt()
    async def handle_get_prompt(name: str, arguments: dict[str, str] | None) -> types.GetPromptResult:
        if name != "reliability_triage":
            raise ValueError(f"unknown prompt {name!r}")
        args = arguments or {}
        symptoms = args.get("symptoms", "(describe symptoms)")
        service = args.get("service", "unknown service")
        text = f"""You are triaging an incident using **Agentic Reliability Engineering (ARE)**.

Affected service: {service}
Symptoms: {symptoms}

Follow the ARE loop:
1. **Observe** — gather SLIs, logs, recent deploys, open alerts (use are_status, are_list_incidents).
2. **Decide** — classify severity; pick a workflow from are_list_workflows.
3. **Act** — run are_run_workflow with appropriate autonomy; use auto_approve only for safe steps.
4. **Verify** — confirm health via are_run_watch_once or workflow verifiers.

Autonomy: prefer act-with-approval for destructive steps. Log rationale for audit."""
        return types.GetPromptResult(
            description="ARE incident triage",
            messages=[types.PromptMessage(role="user", content=types.TextContent(type="text", text=text))],
        )

    return server


async def run_stdio() -> None:
    """Run the MCP server over stdio (Cursor, Claude Desktop, etc.)."""
    server = create_server()
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name=SERVER_NAME,
                server_version=SERVER_VERSION,
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )


def list_tools_sync() -> list[types.Tool]:
    """Return registered tool definitions (for tests)."""
    return list(TOOL_DEFINITIONS)
