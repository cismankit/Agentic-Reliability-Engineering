"""Ops platform subcommands for the ARE CLI."""
from __future__ import annotations

import subprocess
import sys
from typing import Optional

import typer

from are.platform.alerts import alert_to_incident, evaluate_all
from are.platform.incidents import create_incident, list_incidents, resolve_incident
from are.platform.registry import load_services, register_service
from are.platform.scheduler import watch_loop
from are.platform.status import ascii_dashboard, platform_status

ops_app = typer.Typer(help="ARE ops platform — services, incidents, watch", no_args_is_help=True)


@ops_app.command("status")
def status_cmd(
    dashboard: bool = typer.Option(False, "--dashboard", "-d", help="Print ASCII dashboard"),
) -> None:
    """Platform health: services, open incidents, recent alerts."""
    if dashboard:
        typer.echo(ascii_dashboard())
        return
    s = platform_status()
    typer.echo("ARE Ops Platform")
    typer.echo(f"  Services:        {s['services_healthy']}/{s['services_total']} healthy")
    typer.echo(f"  Open incidents:  {s['open_incidents']}")
    typer.echo(f"  Active alerts:   {s['alert_count']}")
    typer.echo(
        f"  SLO budget:      {s['slo']['budget_remaining_pct']}% remaining "
        f"(burn {s['slo']['burn_rate_1h']}x)"
    )
    if s["recent_alerts"]:
        typer.echo("\nRecent alerts:")
        for a in s["recent_alerts"][:5]:
            typer.echo(f"  [{a['severity']}] {a['rule']}: {a['message'][:60]}")
    if s["incidents"]:
        typer.echo("\nOpen incidents:")
        for inc in s["incidents"][:5]:
            typer.echo(f"  {inc['id']} [{inc['severity']}] {inc['title'][:50]}")


@ops_app.command("services")
def services_cmd(
    register: bool = typer.Option(False, "--register", help="Register a new service"),
    service_id: Optional[str] = typer.Option(None, "--id", help="Service id"),
    name: Optional[str] = typer.Option(None, "--name", help="Display name"),
    health_url: Optional[str] = typer.Option(None, "--health-url", help="Health endpoint URL"),
    owner: Optional[str] = typer.Option("platform-team", "--owner", help="Owner team"),
) -> None:
    """List or register services."""
    if register:
        if not service_id or not name or not health_url:
            typer.echo("--register requires --id, --name, and --health-url", err=True)
            raise typer.Exit(code=1)
        from are.platform.registry import Service

        svc = register_service(
            Service(id=service_id, name=name, health_url=health_url, owner=owner or "platform-team")
        )
        typer.echo(f"Registered {svc.id} ({svc.name})")
        return

    services = load_services()
    if not services:
        typer.echo("No services registered.")
        return
    typer.echo(f"{'ID':<14} {'NAME':<20} {'OWNER':<16} HEALTH")
    for svc in services:
        typer.echo(f"{svc.id:<14} {svc.name:<20} {svc.owner:<16} {svc.health_url}")


incidents_app = typer.Typer(help="Incident management", no_args_is_help=True)
ops_app.add_typer(incidents_app, name="incidents")


@incidents_app.callback(invoke_without_command=True)
def incidents_list(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    _print_incidents()


@incidents_app.command("list")
def incidents_list_cmd(
    status: Optional[str] = typer.Option(None, "--status", "-s", help="Filter by status"),
) -> None:
    """List incidents."""
    _print_incidents(status=status)


def _print_incidents(status: str | None = None) -> None:
    items = list_incidents(status=status)
    if not items:
        typer.echo("No incidents.")
        return
    typer.echo(f"{'ID':<10} {'SEV':<10} {'STATUS':<10} TITLE")
    for inc in items:
        typer.echo(f"{inc.id:<10} {inc.severity:<10} {inc.status:<10} {inc.title[:40]}")


@incidents_app.command("create")
def incidents_create_cmd(
    title: str = typer.Argument(..., help="Incident title"),
    severity: str = typer.Option("warning", "--severity", "-s"),
    service: str = typer.Option("", "--service"),
    runbook: str = typer.Option("", "--runbook"),
) -> None:
    """Create a new incident."""
    inc = create_incident(title, severity=severity, service=service, runbook=runbook)
    typer.echo(f"Created {inc.id}: {inc.title}")


@incidents_app.command("resolve")
def incidents_resolve_cmd(
    incident_id: str = typer.Argument(..., help="Incident id (e.g. INC-001)"),
) -> None:
    """Resolve an incident."""
    inc = resolve_incident(incident_id)
    if not inc:
        typer.echo(f"Incident {incident_id!r} not found.", err=True)
        raise typer.Exit(code=1)
    typer.echo(f"Resolved {inc.id}")


@ops_app.command("alerts")
def alerts_cmd(
    to_incident: bool = typer.Option(False, "--to-incident", help="Create incidents from alerts"),
) -> None:
    """Evaluate alert rules and show fired alerts."""
    alerts = evaluate_all()
    if not alerts:
        typer.echo("No alerts fired.")
        return
    for alert in alerts:
        typer.echo(f"[{alert.severity}] {alert.id} {alert.rule}: {alert.message}")
        if to_incident:
            inc = alert_to_incident(alert)
            typer.echo(f"  → incident {inc.id}")


@ops_app.command("watch")
def watch_cmd(
    interval: int = typer.Option(30, "--interval", "-i", help="Seconds between ticks"),
    once: bool = typer.Option(False, "--once", help="Run a single tick and exit"),
    fire_incidents: bool = typer.Option(False, "--fire-incidents", help="Auto-create incidents from alerts"),
) -> None:
    """Periodic health loop (Ctrl+C to stop)."""
    typer.echo("ARE ops watch — probing services and evaluating alerts")
    if once:
        typer.echo("(single tick mode)")
    try:
        for tick in watch_loop(interval_sec=float(interval), once=once, fire_incidents=fire_incidents):
            healthy = sum(1 for s in tick.services if s.get("healthy"))
            typer.echo(
                f"{tick.timestamp[:19]}  services {healthy}/{len(tick.services)} healthy  "
                f"alerts {len(tick.alerts)}"
            )
            for alert in tick.alerts:
                typer.echo(f"  alert: [{alert['severity']}] {alert['message'][:60]}")
    except KeyboardInterrupt:
        typer.echo("\nWatch stopped.")


@ops_app.command("dashboard")
def dashboard_cmd(
    streamlit: bool = typer.Option(False, "--streamlit", help="Launch Streamlit UI"),
    port: int = typer.Option(8501, "--port", "-p"),
) -> None:
    """Print ASCII summary or launch Streamlit ops dashboard."""
    if streamlit:
        import pathlib

        root = pathlib.Path(__file__).resolve().parent.parent
        typer.echo(f"Launching Streamlit on port {port}…")
        subprocess.run(
            [
                sys.executable,
                "-m",
                "streamlit",
                "run",
                str(root / "ui" / "app.py"),
                "--server.headless",
                "true",
                f"--server.port={port}",
            ],
            cwd=root,
        )
        return
    typer.echo(ascii_dashboard())
