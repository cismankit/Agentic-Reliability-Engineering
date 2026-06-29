"""Streamlit ops dashboard for ARE — multi-page local ops platform."""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import streamlit as st

from are.platform.alerts import evaluate_all
from are.platform.incidents import create_incident, list_incidents, resolve_incident
from are.platform.registry import Service, load_services, register_service
from are.platform.status import platform_status
from are.sre.activities import SRE_ACTIVITIES
from are.sre.audit import read_recent
from are.sre.autonomy import AutonomyLevel
from are.sre.runbook import list_workflows
from shared.config import check_backend_status, get_config
from shared.runner import DEFAULT_MAX_ITERATIONS, LoopEvent, read_solution, run_stage
from shared.sre_runner import SREEvent, run_workflow

st.set_page_config(page_title="ARE Ops", page_icon="⚙", layout="wide")

PAGES = [
    "Overview",
    "Incidents",
    "Workflows",
    "Services",
    "Audit log",
    "Coding loops",
]

STAGE_LABELS = {
    "stage0": "Stage 0 — Bare loop",
    "stage1": "Stage 1 — Guardrails",
}

AUTONOMY_LABELS = {
    "observe-only": "Observe only",
    "suggest": "Suggest (no act)",
    "act-with-approval": "Act with approval",
    "act-autonomous": "Act autonomous",
}


def _format_loop_log(event: LoopEvent) -> str:
    if event.kind == "iteration_start":
        return f"=== iteration {event.iteration} / {event.max_iterations} ==="
    if event.kind == "code_written":
        return f"wrote {event.lines} lines to solution.py"
    if event.kind == "no_code":
        return "agent returned no code block"
    if event.kind == "tests_run":
        status = "PASS" if event.passed else "FAIL"
        return f"pytest: {status}"
    if event.kind == "tests_red":
        return event.message
    if event.kind in ("converged", "cap_reached", "finished"):
        return event.message
    return ""


def _format_sre_log(event: SREEvent) -> str:
    if event.kind == "workflow_start":
        return f"=== {event.message} (autonomy: {event.detail.get('autonomy')}) ==="
    if event.kind == "phase_start":
        return f"--- {event.phase}: {event.message}"
    if event.kind == "step_done":
        mark = " ✓" if event.passed is True else (" ✗" if event.passed is False else "")
        return f"[{event.phase}] {event.step_id}: {event.message}{mark}"
    if event.kind == "approval_required":
        return f"⚠ approval required: {event.message}"
    if event.kind == "approval_denied":
        return "✗ action denied"
    if event.kind == "suggestion":
        return f"💡 {event.message}"
    if event.kind == "finished":
        return event.message
    if event.kind == "phase_skipped":
        return f"(skipped {event.phase})"
    return ""


def page_overview() -> None:
    st.header("Platform overview")
    status = platform_status()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Services healthy", f"{status['services_healthy']}/{status['services_total']}")
    c2.metric("Open incidents", status["open_incidents"])
    c3.metric("Active alerts", status["alert_count"])
    c4.metric("SLO budget", f"{status['slo']['budget_remaining_pct']}%")

    st.subheader("Service health")
    for hr in status["services"]:
        svc = hr["service"]
        h = hr["health"]
        icon = "🟢" if h.get("healthy") else "🔴"
        st.write(f"{icon} **{svc['name']}** (`{svc['id']}`) — code {h.get('status_code', 0)}")

    st.subheader("Recent alerts")
    if status["recent_alerts"]:
        for a in status["recent_alerts"][:5]:
            st.warning(f"[{a['severity']}] {a['message']}")
    else:
        st.info("No alerts fired.")

    st.subheader("Recent audit")
    recent = status["recent_audit"]
    if recent:
        st.code("\n".join(f"{r.get('ts','?')[:19]} {r.get('event')} {r.get('workflow')}" for r in recent))
    else:
        st.info("No audit entries yet.")


def page_incidents() -> None:
    st.header("Incidents")
    col1, col2 = st.columns([2, 1])
    with col2:
        st.subheader("Create")
        title = st.text_input("Title", key="inc_title")
        severity = st.selectbox("Severity", ["info", "warning", "critical"], key="inc_sev")
        service = st.text_input("Service", value="demo-api", key="inc_svc")
        runbook = st.selectbox("Runbook", [""] + [w.id for w in list_workflows()], key="inc_rb")
        if st.button("Create incident", type="primary"):
            inc = create_incident(title, severity=severity, service=service, runbook=runbook)
            st.success(f"Created {inc.id}")
            st.rerun()

    with col1:
        items = list_incidents()
        if not items:
            st.info("No incidents.")
            return
        for inc in items:
            with st.expander(f"{inc.id} [{inc.severity}] {inc.title}", expanded=inc.status == "open"):
                st.write(f"Status: **{inc.status}** | Service: {inc.service} | Runbook: {inc.runbook or '—'}")
                if inc.description:
                    st.caption(inc.description)
                if inc.status == "open" and st.button(f"Resolve {inc.id}", key=f"resolve_{inc.id}"):
                    resolve_incident(inc.id)
                    st.rerun()


def page_workflows() -> None:
    st.header("SRE workflows")
    workflows = list_workflows()
    wf_ids = [w.id for w in workflows]
    workflow = st.selectbox(
        "Workflow",
        wf_ids,
        format_func=lambda w: next((x.name for x in workflows if x.id == w), w),
    )
    book = next(w for w in workflows if w.id == workflow)
    activity = SRE_ACTIVITIES.get(book.activity)
    if activity:
        st.caption(activity.description)

    autonomy_key = st.selectbox(
        "Autonomy",
        list(AUTONOMY_LABELS.keys()),
        index=list(AUTONOMY_LABELS.keys()).index(book.autonomy.value),
        format_func=lambda k: AUTONOMY_LABELS[k],
    )
    auto_approve = st.checkbox("Auto-approve safe actions")
    approve_destructive = st.checkbox("Approve destructive actions")
    run_sre = st.button("Run workflow", type="primary")

    sre_log = st.empty()
    if run_sre:
        lines: list[str] = []
        level = AutonomyLevel.from_str(autonomy_key)

        def ui_approve(_prompt: str, detail: dict) -> bool:
            if detail.get("destructive"):
                return approve_destructive
            return auto_approve

        for event in run_workflow(workflow, autonomy=level, auto_approve_safe=auto_approve, approve=ui_approve):
            line = _format_sre_log(event)
            if line:
                lines.append(line)
                sre_log.code("\n".join(lines))


def page_services() -> None:
    st.header("Service registry")
    services = load_services()
    for svc in services:
        st.write(f"**{svc.name}** (`{svc.id}`) — owner: {svc.owner}")
        st.caption(f"Health: {svc.health_url} | SLO {svc.slo_target_pct}% | Budget {svc.error_budget_remaining_pct}%")

    st.divider()
    st.subheader("Register service")
    sid = st.text_input("ID", key="svc_id")
    sname = st.text_input("Name", key="svc_name")
    url = st.text_input("Health URL", key="svc_url")
    owner = st.text_input("Owner", value="platform-team", key="svc_owner")
    if st.button("Register"):
        if sid and sname and url:
            register_service(Service(id=sid, name=sname, health_url=url, owner=owner))
            st.success(f"Registered {sid}")
            st.rerun()


def page_audit() -> None:
    st.header("Audit log")
    query = st.text_input("Filter (workflow or event)")
    limit = st.slider("Entries", 10, 100, 30)
    entries = read_recent(limit=limit)
    if query:
        q = query.lower()
        entries = [e for e in entries if q in json.dumps(e).lower()]
    if not entries:
        st.info("No matching audit entries.")
        return
    for rec in reversed(entries):
        st.text(f"{rec.get('ts','?')[:19]}  {rec.get('event'):15}  {rec.get('workflow')}  {rec.get('phase','')}")


def page_coding_loops() -> None:
    st.header("Coding loops")
    config = get_config()
    backend_status = check_backend_status(config)

    c1, c2 = st.columns(2)
    with c1:
        backend = st.selectbox("Backend", ["ollama", "openai", "lmstudio", "anthropic"])
        model = st.text_input("Model", value=config.model)
    with c2:
        stage = st.selectbox("Stage", ["stage0", "stage1"], format_func=lambda s: STAGE_LABELS[s])
        max_iterations = st.number_input("Max iterations", 1, 50, DEFAULT_MAX_ITERATIONS[stage])  # type: ignore[index]

    if backend_status.reachable:
        st.success(backend_status.message)
    else:
        st.error(backend_status.message)

    run_clicked = st.button("Run stage", type="primary")
    log_box = st.empty()
    code_box = st.empty()

    if run_clicked:
        import os

        os.environ["AGENT_BACKEND"] = backend
        os.environ["AGENT_MODEL"] = model
        lines: list[str] = []
        for event in run_stage(stage, max_iterations=int(max_iterations)):  # type: ignore[arg-type]
            line = _format_loop_log(event)
            if line:
                lines.append(line)
                log_box.code("\n".join(lines))
        code_box.code(read_solution() or "# (empty)", language="python")
    else:
        code_box.code(read_solution() or "# (empty)", language="python")


def main() -> None:
    st.sidebar.title("ARE Ops")
    page = st.sidebar.radio("Navigate", PAGES)
    st.sidebar.caption("Local ops platform — services, incidents, workflows, audit.")
    st.sidebar.link_button("Open full dashboard", "http://localhost:3000/app", use_container_width=True)

    alerts = evaluate_all()
    if alerts:
        st.sidebar.warning(f"{len(alerts)} active alert(s)")

    if page == "Overview":
        page_overview()
    elif page == "Incidents":
        page_incidents()
    elif page == "Workflows":
        page_workflows()
    elif page == "Services":
        page_services()
    elif page == "Audit log":
        page_audit()
    elif page == "Coding loops":
        page_coding_loops()


if __name__ == "__main__":
    main()
