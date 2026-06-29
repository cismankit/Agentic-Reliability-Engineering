"""Registry mapping canonical SRE activities to ARE observe → decide → act → verify."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LoopPhase:
    """What each ARE loop phase does for an SRE activity."""

    observe: str
    decide: str
    act: str
    verify: str


@dataclass(frozen=True)
class SREActivity:
    id: str
    name: str
    description: str
    phases: LoopPhase


SRE_ACTIVITIES: dict[str, SREActivity] = {
    "monitoring": SREActivity(
        id="monitoring",
        name="Monitoring & alerting",
        description="SLIs, SLOs, signals, and alert routing.",
        phases=LoopPhase(
            observe="Collect SLI signals (latency, errors, saturation).",
            decide="Compare against SLO thresholds; classify burn severity.",
            act="Page on-call, tune alert noise, or open ticket.",
            verify="Confirm alert fired and dashboard reflects state.",
        ),
    ),
    "incident_response": SREActivity(
        id="incident_response",
        name="Incident response",
        description="Triage, mitigation, and stakeholder communication.",
        phases=LoopPhase(
            observe="Gather symptoms: logs, traces, recent deploys, user reports.",
            decide="Assess severity, hypothesize root cause, pick mitigation.",
            act="Execute runbook steps: rollback, scale, feature flag, comms.",
            verify="Health checks green; error rate back within SLO.",
        ),
    ),
    "oncall_runbooks": SREActivity(
        id="oncall_runbooks",
        name="On-call & runbooks",
        description="Declarative procedures for recurring operational tasks.",
        phases=LoopPhase(
            observe="Match incoming page or ticket to runbook catalog.",
            decide="Select steps and autonomy level for this invocation.",
            act="Run runbook steps with human gates where required.",
            verify="Each step verifier passes; audit log complete.",
        ),
    ),
    "capacity": SREActivity(
        id="capacity",
        name="Capacity & performance",
        description="Right-size resources and tune for latency/throughput.",
        phases=LoopPhase(
            observe="CPU, memory, queue depth, p99 latency trends.",
            decide="Forecast saturation; recommend scale or optimize.",
            act="Scale replicas, adjust limits, or schedule capacity work.",
            verify="Utilization in target band; latency within SLO.",
        ),
    ),
    "change_release": SREActivity(
        id="change_release",
        name="Change & release reliability",
        description="Safe deploys, canaries, and rollback discipline.",
        phases=LoopPhase(
            observe="Deploy events, canary metrics, error budget state.",
            decide="Proceed, pause, or rollback based on guardrails.",
            act="Promote, hold, or revert release.",
            verify="Smoke tests pass; post-deploy metrics stable.",
        ),
    ),
    "postmortem": SREActivity(
        id="postmortem",
        name="Postmortems & blameless review",
        description="Structured learning from incidents.",
        phases=LoopPhase(
            observe="Timeline, actions taken, contributing factors.",
            decide="Root cause categories and action-item owners.",
            act="Draft postmortem doc; schedule review.",
            verify="Checklist complete; follow-ups tracked.",
        ),
    ),
    "toil_reduction": SREActivity(
        id="toil_reduction",
        name="Toil reduction & automation",
        description="Eliminate repetitive manual operational work.",
        phases=LoopPhase(
            observe="Count manual interventions; identify repeat patterns.",
            decide="Prioritize automations by frequency and risk.",
            act="Implement runbook or script; delegate to agent loop.",
            verify="Manual task count drops; automation verifier green.",
        ),
    ),
    "error_budget": SREActivity(
        id="error_budget",
        name="Error budgets & reliability targets",
        description="SLO compliance and burn-rate policy.",
        phases=LoopPhase(
            observe="Error budget remaining; multi-window burn rates.",
            decide="Budget exhausted? Freeze risky changes?",
            act="Enforce release freeze or escalate to leadership.",
            verify="Burn rate normalized; budget trajectory healthy.",
        ),
    ),
}


def activity_for(workflow_activity: str) -> SREActivity | None:
    return SRE_ACTIVITIES.get(workflow_activity)
