"""SRE workflow runner — observe → decide → act → verify with human gates."""
from __future__ import annotations

import pathlib
import re
import subprocess
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable, Iterator

from are.sre.audit import append_audit
from are.sre.autonomy import AutonomyLevel, needs_approval, should_run_phase
from are.sre.runbook import Runbook, load_runbook
from are.sre.verifiers import run_verifier
from are.sre.verifiers import http as _http  # noqa: F401 — register verifiers
from are.sre.verifiers import metric as _metric  # noqa: F401
from are.sre.verifiers import pytest_verifier as _pytest  # noqa: F401
from are.sre.verifiers import shell as _shell  # noqa: F401

ROOT = pathlib.Path(__file__).resolve().parent.parent
ApprovalFn = Callable[[str, dict[str, Any]], bool]


def _suggest_runbook_for_alert(rule: str) -> str:
    mapping = {
        "health_check_failed": "health_check",
        "log_errors": "log_scan",
        "slo_burn_high": "slo_burn",
        "slo_budget_low": "slo_burn",
    }
    return mapping.get(rule, "incident_triage")


@dataclass
class SREEvent:
    kind: str
    phase: str = ""
    step_id: str = ""
    message: str = ""
    passed: bool | None = None
    detail: dict[str, Any] = field(default_factory=dict)
    needs_approval: bool = False


def _render(template: str, context: dict[str, Any]) -> str:
    """Simple {var} substitution from flat context keys."""

    def repl(match: re.Match[str]) -> str:
        key = match.group(1)
        return str(context.get(key, match.group(0)))

    return re.sub(r"\{(\w+)\}", repl, template)


def _run_observe_step(step: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
    step_id = step.get("id", "observe")
    stype = step.get("type", "shell")
    result: dict[str, Any] = {"id": step_id, "type": stype}

    if stype == "shell":
        command = _render(step.get("command", ""), context)
        proc = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            cwd=step.get("cwd") or context.get("root"),
        )
        result.update(
            stdout=proc.stdout.strip(),
            stderr=proc.stderr.strip(),
            exit_code=proc.returncode,
        )
    elif stype == "file_read":
        path = pathlib.Path(_render(step.get("path", ""), context))
        if not path.is_absolute():
            path = pathlib.Path(context.get("root", ".")) / path
        result["content"] = path.read_text(encoding="utf-8") if path.exists() else ""
        result["exists"] = path.exists()
    elif stype == "metric_file":
        path = pathlib.Path(_render(step.get("path", ""), context))
        if not path.is_absolute():
            path = pathlib.Path(context.get("root", ".")) / path
        import json

        result["metrics"] = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    elif stype == "alerts":
        from are.platform.alerts import evaluate_all

        alerts = evaluate_all()
        result["alerts"] = [a.to_dict() for a in alerts]
        result["count"] = len(alerts)
    elif stype == "incidents":
        from are.platform.incidents import list_incidents

        status_filter = step.get("status")
        incidents = list_incidents(status=status_filter)
        result["incidents"] = [i.to_dict() for i in incidents]
        result["count"] = len(incidents)
    elif stype == "deploy_version":
        from are.platform.deploy import current_version

        result["version"] = current_version()
    else:
        result["error"] = f"unknown observe type {stype!r}"

    context.setdefault("observe", {})[step_id] = result
    return result


def _run_decide_step(
    step: dict[str, Any],
    context: dict[str, Any],
) -> dict[str, Any]:
    step_id = step.get("id", "decide")
    stype = step.get("type", "rules")
    outcome: dict[str, Any] = {"id": step_id, "type": stype}

    if stype == "rules":
        source_id = step.get("source", "")
        field_name = step.get("field", "stdout")
        source = context.get("observe", {}).get(source_id, {})
        value = str(source.get(field_name, ""))
        matched = False
        for rule in step.get("rules", []):
            pattern = rule.get("match", "*")
            if pattern == "*" or pattern == "default":
                if matched:
                    continue
            elif pattern not in value and value != pattern:
                continue
            outcome.update(
                outcome=rule.get("outcome", "unknown"),
                severity=rule.get("severity", "info"),
                recommendation=rule.get("recommendation", ""),
            )
            matched = True
            break
        if not matched:
            outcome.update(outcome="unknown", severity="info", recommendation="")
    elif stype == "metric_burn":
        source_id = step.get("source", "")
        metrics = context.get("observe", {}).get(source_id, {}).get("metrics", {})
        burn_rate = float(metrics.get("burn_rate_1h", 0))
        budget_remaining = float(metrics.get("error_budget_remaining_pct", 100))
        threshold = float(step.get("burn_threshold", 2.0))
        budget_floor = float(step.get("budget_floor_pct", 10))
        if burn_rate >= threshold:
            outcome.update(
                outcome="budget_burning",
                severity="critical",
                recommendation=step.get(
                    "burn_recommendation",
                    "Freeze risky releases; investigate error spike.",
                ),
            )
        elif budget_remaining < budget_floor:
            outcome.update(
                outcome="budget_low",
                severity="warning",
                recommendation=step.get(
                    "low_budget_recommendation",
                    "Slow release cadence until budget recovers.",
                ),
            )
        else:
            outcome.update(
                outcome="healthy",
                severity="info",
                recommendation="Error budget within policy.",
            )
        outcome["burn_rate_1h"] = burn_rate
        outcome["error_budget_remaining_pct"] = budget_remaining
    elif stype == "log_patterns":
        source_id = step.get("source", "")
        content = context.get("observe", {}).get(source_id, {}).get("content", "")
        patterns = step.get("patterns", [])
        hits: list[str] = []
        for pat in patterns:
            if re.search(pat.get("regex", ""), content, re.MULTILINE):
                hits.append(pat.get("name", pat.get("regex", "")))
        if hits:
            outcome.update(
                outcome="errors_found",
                severity="warning",
                recommendation=step.get(
                    "recommendation",
                    f"Found patterns: {', '.join(hits)}. Review and remediate.",
                ),
                hits=hits,
            )
        else:
            outcome.update(
                outcome="clean",
                severity="info",
                recommendation="No error patterns detected.",
            )
    elif stype == "alert_triage":
        alerts = context.get("observe", {}).get(step.get("source", ""), {}).get("alerts", [])
        health = context.get("observe", {}).get("health_probe", {})
        health_code = str(health.get("stdout", ""))
        if alerts:
            top = alerts[0]
            outcome.update(
                outcome="alert_fired",
                severity=top.get("severity", "warning"),
                recommendation=step.get(
                    "alert_recommendation",
                    f"Alert {top.get('rule')}: {top.get('message')}. Run suggested runbook.",
                ),
                alert=top,
                suggested_runbook=_suggest_runbook_for_alert(top.get("rule", "")),
            )
        elif health_code != "200":
            outcome.update(
                outcome="service_down",
                severity="critical",
                recommendation="Service down — start incident bridge, check recent deploys.",
                suggested_runbook="health_check",
            )
        else:
            outcome.update(
                outcome="all_clear",
                severity="info",
                recommendation="No active alerts. Monitor and close incident if stable.",
                suggested_runbook="",
            )
    else:
        outcome["error"] = f"unknown decide type {stype!r}"

    context.setdefault("decide", {})[step_id] = outcome
    context["decision"] = outcome
    return outcome


def _run_act_step(
    step: dict[str, Any],
    context: dict[str, Any],
    *,
    approved: bool,
) -> dict[str, Any]:
    step_id = step.get("id", "act")
    stype = step.get("type", "suggest")
    when = step.get("when_outcome")
    decision = context.get("decision", {})
    if when and decision.get("outcome") != when:
        return {"id": step_id, "skipped": True, "reason": f"outcome != {when}"}

    result: dict[str, Any] = {"id": step_id, "type": stype, "skipped": False}

    if stype == "suggest":
        result["message"] = _render(step.get("message", ""), {**context, **decision})
        result["executed"] = False
    elif stype == "shell":
        if not approved:
            result.update(skipped=True, reason="not approved", executed=False)
        else:
            command = _render(step.get("command", ""), {**context, **decision})
            proc = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                cwd=step.get("cwd") or context.get("root"),
            )
            result.update(
                executed=True,
                stdout=proc.stdout.strip(),
                stderr=proc.stderr.strip(),
                exit_code=proc.returncode,
            )
    elif stype == "write_file":
        if not approved:
            result.update(skipped=True, reason="not approved", executed=False)
        else:
            path = pathlib.Path(_render(step.get("path", ""), context))
            if not path.is_absolute():
                path = pathlib.Path(context.get("root", ".")) / path
            path.parent.mkdir(parents=True, exist_ok=True)
            content = _render(step.get("content", ""), {**context, **decision})
            path.write_text(content, encoding="utf-8")
            result.update(executed=True, path=str(path))
    elif stype == "incident_create":
        if not approved:
            result.update(skipped=True, reason="not approved", executed=False)
        else:
            from are.platform.incidents import create_incident

            decision = context.get("decision", {})
            alert = decision.get("alert", {})
            title = step.get("title") or alert.get("message") or decision.get("recommendation", "Incident")
            inc = create_incident(
                str(title)[:120],
                severity=decision.get("severity", step.get("severity", "warning")),
                service=alert.get("service", step.get("service", "demo-api")),
                description=decision.get("recommendation", ""),
                runbook=decision.get("suggested_runbook", step.get("runbook", "incident_triage")),
                alert_id=alert.get("id", ""),
            )
            context["incident_id"] = inc.id
            result.update(executed=True, incident_id=inc.id, incident=inc.to_dict())
    elif stype == "deploy":
        if not approved:
            result.update(skipped=True, reason="not approved", executed=False)
        else:
            from are.platform.deploy import simulate_deploy

            info = simulate_deploy(step.get("version"))
            context["deploy_version"] = info["version"]
            result.update(executed=True, **info)
    elif stype == "postmortem":
        if not approved:
            result.update(skipped=True, reason="not approved", executed=False)
        else:
            from are.platform.postmortem import generate_postmortem_draft

            incident_id = step.get("incident_id") or context.get("incident_id")
            path_str, content = generate_postmortem_draft(incident_id=incident_id)
            result.update(executed=True, path=path_str, content_preview=content[:200])
    else:
        result["error"] = f"unknown act type {stype!r}"

    context.setdefault("act", {})[step_id] = result
    return result


def run_workflow(
    workflow_id: str,
    *,
    autonomy: AutonomyLevel | None = None,
    auto_approve_safe: bool = False,
    approve: ApprovalFn | None = None,
    audit_path: pathlib.Path | None = None,
    workflows_dir: pathlib.Path | None = None,
) -> Iterator[SREEvent]:
    """Execute an SRE runbook and yield events for CLI/UI streaming."""
    book = load_runbook(workflow_id, workflows_dir=workflows_dir)
    level = autonomy or book.autonomy
    context: dict[str, Any] = {"root": str(ROOT), "workflow_id": book.id}
    approve = approve or (lambda _msg, _detail: False)
    started_at = datetime.now(timezone.utc).isoformat()
    t0 = time.monotonic()
    final_passed: bool | None = None

    append_audit("workflow_start", book.id, detail={"autonomy": level.value}, path=audit_path)
    yield SREEvent("workflow_start", message=book.name, detail={"id": book.id, "autonomy": level.value})

    # --- OBSERVE ---
    if should_run_phase(level, "observe"):
        yield SREEvent("phase_start", phase="observe", message="Collecting signals…")
        for step in book.observe:
            step_id = step.get("id", "observe")
            yield SREEvent("step_start", phase="observe", step_id=step_id)
            result = _run_observe_step(step, context)
            append_audit("observe", book.id, phase="observe", detail=result, path=audit_path)
            yield SREEvent(
                "step_done",
                phase="observe",
                step_id=step_id,
                message=str(result.get("stdout") or result.get("metrics") or result.get("content", ""))[:200],
                detail=result,
            )
    else:
        yield SREEvent("phase_skipped", phase="observe", message="autonomy blocks observe")

    # --- DECIDE ---
    if should_run_phase(level, "decide"):
        yield SREEvent("phase_start", phase="decide", message="Evaluating signals…")
        for step in book.decide:
            step_id = step.get("id", "decide")
            yield SREEvent("step_start", phase="decide", step_id=step_id)
            result = _run_decide_step(step, context)
            append_audit("decide", book.id, phase="decide", detail=result, path=audit_path)
            yield SREEvent(
                "step_done",
                phase="decide",
                step_id=step_id,
                message=f"outcome={result.get('outcome')} severity={result.get('severity')}",
                detail=result,
            )
    else:
        yield SREEvent("phase_skipped", phase="decide", message="observe-only — skipping decide")

    # --- ACT ---
    if should_run_phase(level, "act"):
        yield SREEvent("phase_start", phase="act", message="Taking or suggesting action…")
        for step in book.act:
            step_id = step.get("id", "act")
            destructive = bool(step.get("destructive", False))
            gate = needs_approval(level, destructive, auto_approve_safe=auto_approve_safe)
            prompt = step.get("message") or step.get("command") or step_id
            approved = True
            if gate:
                yield SREEvent(
                    "approval_required",
                    phase="act",
                    step_id=step_id,
                    message=str(prompt),
                    needs_approval=True,
                    detail={"destructive": destructive},
                )
                approved = approve(str(prompt), step)
                append_audit(
                    "approval",
                    book.id,
                    phase="act",
                    detail={"step": step_id, "approved": approved},
                    path=audit_path,
                )
                if not approved:
                    yield SREEvent(
                        "approval_denied",
                        phase="act",
                        step_id=step_id,
                        message="Human denied action",
                    )
            result = _run_act_step(step, context, approved=approved)
            append_audit("act", book.id, phase="act", detail=result, path=audit_path)
            yield SREEvent(
                "step_done",
                phase="act",
                step_id=step_id,
                message=result.get("message") or ("executed" if result.get("executed") else "skipped"),
                detail=result,
            )
    elif level == AutonomyLevel.SUGGEST:
        rec = context.get("decision", {}).get("recommendation", "")
        if rec:
            yield SREEvent("suggestion", phase="act", message=rec)
            append_audit("suggest", book.id, phase="act", detail={"recommendation": rec}, path=audit_path)

    # --- VERIFY ---
    if should_run_phase(level, "verify"):
        yield SREEvent("phase_start", phase="verify", message="Running verifiers…")
        all_passed = True
        for step in book.verify:
            step_id = step.get("id", "verify")
            yield SREEvent("step_start", phase="verify", step_id=step_id)
            vresult = run_verifier(step, context)
            append_audit(
                "verify",
                book.id,
                phase="verify",
                detail={"passed": vresult.passed, "message": vresult.message},
                path=audit_path,
            )
            if not vresult.passed:
                all_passed = False
            yield SREEvent(
                "step_done",
                phase="verify",
                step_id=step_id,
                passed=vresult.passed,
                message=vresult.message,
                detail=vresult.detail or {},
            )
        yield SREEvent(
            "finished",
            phase="verify",
            passed=all_passed,
            message="all verifiers passed" if all_passed else "one or more verifiers failed",
        )
        final_passed = all_passed
    else:
        yield SREEvent("finished", message="workflow complete (observe-only)")

    append_audit("workflow_end", book.id, path=audit_path)
    duration_ms = int((time.monotonic() - t0) * 1000)
    try:
        from are.connectors.prometheus import get_metrics_collector
        from are.platform.events import emit
        from are.platform.runs import record_run

        run = record_run(
            book.id,
            autonomy=level.value,
            passed=final_passed,
            duration_ms=duration_ms,
            started_at=started_at,
        )
        get_metrics_collector().inc_workflow_run()
        emit(
            "workflow.completed",
            workflow=book.id,
            run_id=run.id,
            passed=final_passed,
            duration_ms=duration_ms,
            autonomy=level.value,
        )
    except Exception:  # noqa: BLE001
        pass


def workflow_status(workflows_dir: pathlib.Path | None = None) -> dict[str, Any]:
    from are.sre.audit import read_recent
    from are.sre.runbook import list_workflows

    books = list_workflows(workflows_dir)
    recent = read_recent(limit=5)
    return {
        "workflows": [{"id": b.id, "name": b.name, "activity": b.activity} for b in books],
        "recent_audit": recent,
    }
