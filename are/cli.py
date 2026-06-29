"""Unified terminal CLI for the Loop → Program stages."""
from __future__ import annotations

import pathlib
import subprocess
import sys

import typer

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from are.ops_cli import ops_app
from are.sre_cli import sre_app
from shared.config import check_backend_status, get_config
from shared.runner import DEFAULT_MAX_ITERATIONS, LoopEvent, run_stage, run_tests

app = typer.Typer(
    help=(
        "Agentic Reliability Engineering (ARE) — agent loops, ops platform, reliability workflows.\n\n"
        "Coding loops: stage0 (bare) and stage1 (verifier + halt).\n"
        "Ops: services, incidents, alerts, watch loop.\n"
        "Reliability: observe → decide → act → verify with autonomy gates.\n"
        "MCP: python -m are.mcp_server (stdio server for Cursor / Claude Desktop)."
    ),
    no_args_is_help=True,
)
app.add_typer(ops_app, name="ops")
app.add_typer(sre_app, name="reliability")
app.add_typer(sre_app, name="sre")

STAGE_HELP = {
    "stage0": "Bare loop — ask the agent and write code. No test verification.",
    "stage1": "Guardrails — run tests each iteration, halt when green or cap hit.",
}


def _format_event(event: LoopEvent) -> str | None:
    if event.kind == "iteration_start":
        return f"\n=== iteration {event.iteration} ==="
    if event.kind == "code_written":
        return f"wrote {event.lines} lines to solution.py"
    if event.kind == "no_code":
        return "agent returned no code block"
    if event.kind == "tests_red":
        return event.message
    if event.kind in ("converged", "cap_reached", "finished"):
        return f"\n{event.message}"
    return None


def _stream_stage(stage: str, max_iterations: int | None) -> None:
    for event in run_stage(stage, max_iterations=max_iterations):  # type: ignore[arg-type]
        line = _format_event(event)
        if line:
            print(line)
        if event.kind == "tests_run" and event.passed is False:
            print("tests red — feeding failures back to the agent")


@app.command("run")
def run_cmd(
    stage: str = typer.Argument(
        ...,
        help="Stage to run: stage0 or stage1",
        metavar="STAGE",
    ),
    max_iterations: int | None = typer.Option(
        None,
        "--max-iterations",
        "-n",
        help="Override the default iteration cap for this stage",
    ),
) -> None:
    """Run an agent loop stage with live iteration output."""
    if stage not in STAGE_HELP:
        typer.echo(f"Unknown stage {stage!r}. Choose stage0 or stage1.", err=True)
        raise typer.Exit(code=1)
    typer.echo(f"Running {stage}: {STAGE_HELP[stage]}")
    _stream_stage(stage, max_iterations)


@app.command("status")
def status_cmd() -> None:
    """Show backend config and whether the model endpoint is reachable."""
    config = get_config()
    backend_status = check_backend_status(config)

    typer.echo("Agent configuration")
    typer.echo(f"  AGENT_BACKEND     {config.backend}")
    typer.echo(f"  AGENT_MODEL       {config.model}")
    if config.backend.lower() in ("ollama", "openai", "lmstudio"):
        base = config.openai_base_url or f"{config.ollama_base_url}/v1"
        typer.echo(f"  endpoint          {base}")
    reach = "yes" if backend_status.reachable else "no"
    typer.echo(f"  reachable         {reach} — {backend_status.message}")
    if backend_status.models:
        typer.echo(f"  models available  {len(backend_status.models)}")


@app.command("test")
def test_cmd() -> None:
    """Run wiring tests (stub agent, zero tokens)."""
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/test_wiring.py", "-q"],
        cwd=ROOT,
    )
    raise typer.Exit(code=result.returncode)


@app.callback(invoke_without_command=True)
def main(
    ctx: typer.Context,
    interactive: bool = typer.Option(
        False,
        "--interactive",
        "-i",
        help="Pick a stage interactively",
    ),
) -> None:
    """Loop → Program CLI."""
    if ctx.invoked_subcommand is not None:
        return
    if interactive:
        typer.echo("Select a stage:")
        typer.echo("  1) stage0 — bare loop (no verification)")
        typer.echo("  2) stage1 — guardrails (tests + stop rule)")
        choice = typer.prompt("Stage", default="1")
        c = choice.strip().lower()
        stage = "stage1" if c in ("2", "stage1") else "stage0"
        default_n = DEFAULT_MAX_ITERATIONS[stage]  # type: ignore[index]
        max_n = typer.prompt("Max iterations", default=str(default_n))
        _stream_stage(stage, int(max_n))
        return
    typer.echo(ctx.get_help())
