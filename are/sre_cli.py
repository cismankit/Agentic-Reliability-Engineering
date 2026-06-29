"""SRE subcommands for the ARE CLI."""
from __future__ import annotations

import http.server
import pathlib
import threading
from typing import Optional

import typer

from are.sre.activities import SRE_ACTIVITIES
from are.sre.audit import read_recent
from are.sre.autonomy import AutonomyLevel
from are.sre.runbook import list_workflows, load_runbook
from shared.sre_runner import SREEvent, run_workflow, workflow_status

sre_app = typer.Typer(
    help="ARE reliability workflow catalog — agent-verified observe → decide → act → verify (alias: sre)",
    no_args_is_help=True,
)

ROOT = pathlib.Path(__file__).resolve().parent.parent


def _format_sre_event(event: SREEvent) -> str | None:
    if event.kind == "workflow_start":
        return f"\n=== workflow: {event.message} ({event.detail.get('autonomy')}) ==="
    if event.kind == "phase_start":
        return f"\n--- {event.phase}: {event.message}"
    if event.kind == "phase_skipped":
        return f"  (skipped {event.phase}: {event.message})"
    if event.kind == "step_start":
        return f"  [{event.phase}] {event.step_id}…"
    if event.kind == "step_done":
        status = ""
        if event.passed is True:
            status = " ✓"
        elif event.passed is False:
            status = " ✗"
        return f"  [{event.phase}] {event.step_id}: {event.message}{status}"
    if event.kind == "approval_required":
        return f"  ⚠ approval required for {event.step_id}: {event.message}"
    if event.kind == "approval_denied":
        return f"  ✗ approval denied for {event.step_id}"
    if event.kind == "suggestion":
        return f"  💡 {event.message}"
    if event.kind == "finished":
        return f"\n{event.message}"
    return None


def _cli_approve(prompt: str, detail: dict) -> bool:
    typer.echo(f"\nApprove action? {prompt}")
    if detail.get("destructive"):
        typer.echo("  (destructive action)")
    answer = typer.prompt("y/N", default="n")
    return answer.strip().lower() in ("y", "yes")


@sre_app.command("list")
def list_cmd() -> None:
    """List available SRE workflows and activity coverage."""
    typer.echo("SRE workflows:")
    for book in list_workflows():
        activity = SRE_ACTIVITIES.get(book.activity)
        act_name = activity.name if activity else book.activity
        typer.echo(f"  {book.id:20} {book.name}  [{act_name}]")
    typer.echo("\nSRE activity coverage:")
    for act in SRE_ACTIVITIES.values():
        typer.echo(f"  {act.id:20} {act.name}")


@sre_app.command("run")
def run_cmd(
    workflow: str = typer.Argument(..., help="Workflow id (e.g. health_check, log_scan)"),
    autonomy: Optional[str] = typer.Option(
        None,
        "--autonomy",
        "-a",
        help="Override autonomy: observe-only, suggest, act-with-approval, act-autonomous",
    ),
    yes: bool = typer.Option(
        False,
        "--yes",
        "-y",
        help="Auto-approve safe (non-destructive) actions",
    ),
    approve_all: bool = typer.Option(
        False,
        "--approve-all",
        help="Auto-approve all actions including destructive",
    ),
) -> None:
    """Run an SRE workflow (observe → decide → act → verify)."""
    try:
        load_runbook(workflow)
    except FileNotFoundError:
        typer.echo(f"Unknown workflow {workflow!r}. Run `python -m are sre list`.", err=True)
        raise typer.Exit(code=1)

    level = AutonomyLevel.from_str(autonomy) if autonomy else None

    def approve_fn(prompt: str, detail: dict) -> bool:
        if approve_all:
            return True
        if yes and not detail.get("destructive"):
            return True
        return _cli_approve(prompt, detail)

    for event in run_workflow(
        workflow,
        autonomy=level,
        auto_approve_safe=yes,
        approve=approve_fn,
    ):
        line = _format_sre_event(event)
        if line:
            typer.echo(line)


@sre_app.command("status")
def status_cmd() -> None:
    """Show workflow catalog and recent audit log entries."""
    info = workflow_status()
    typer.echo("Registered workflows:")
    for wf in info["workflows"]:
        typer.echo(f"  {wf['id']:20} {wf['name']}  ({wf['activity']})")
    recent = info["recent_audit"]
    typer.echo(f"\nRecent audit ({len(recent)} entries):")
    if not recent:
        typer.echo("  (none — run a workflow first)")
    for rec in recent:
        typer.echo(f"  {rec.get('ts', '?')}  {rec.get('event')}  {rec.get('workflow')}")


@sre_app.command("audit")
def audit_cmd(
    limit: int = typer.Option(20, "--limit", "-n", help="Number of audit entries to show"),
) -> None:
    """Show recent audit log entries."""
    entries = read_recent(limit=limit)
    if not entries:
        typer.echo("No audit entries yet.")
        return
    for rec in entries:
        typer.echo(f"{rec.get('ts')}  {rec.get('event'):15}  {rec.get('workflow')}  {rec.get('phase', '')}")


@sre_app.command("demo-server")
def demo_server_cmd(
    port: int = typer.Option(8765, "--port", "-p", help="Port for demo health endpoint"),
) -> None:
    """Start a local demo HTTP server for health_check workflow."""
    class HealthHandler(http.server.BaseHTTPRequestHandler):
        def do_GET(self) -> None:  # noqa: N802
            if self.path in ("/", "/health"):
                self.send_response(200)
                self.send_header("Content-Type", "text/plain")
                self.end_headers()
                self.wfile.write(b"ok\n")
            else:
                self.send_response(404)
                self.end_headers()

        def log_message(self, format: str, *args) -> None:  # noqa: A003
            typer.echo(f"  {args[0]} {args[1]} {args[2]}")

    server = http.server.HTTPServer(("127.0.0.1", port), HealthHandler)
    typer.echo(f"Demo server listening on http://127.0.0.1:{port}/health")
    typer.echo("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        typer.echo("\nStopped.")


@sre_app.command("activities")
def activities_cmd() -> None:
    """Show SRE → ARE phase mapping for each activity type."""
    for act in SRE_ACTIVITIES.values():
        typer.echo(f"\n{act.name} ({act.id})")
        typer.echo(f"  {act.description}")
        typer.echo(f"  observe → {act.phases.observe}")
        typer.echo(f"  decide  → {act.phases.decide}")
        typer.echo(f"  act     → {act.phases.act}")
        typer.echo(f"  verify  → {act.phases.verify}")
