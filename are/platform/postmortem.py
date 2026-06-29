"""Postmortem draft generation from audit log and incidents."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from are.platform.incidents import list_incidents
from are.platform.paths import AUDIT_PATH, POSTMORTEMS_DIR


def _read_audit_lines(limit: int = 50, path=None) -> list[dict[str, Any]]:
    log_path = path or AUDIT_PATH
    if not log_path.exists():
        return []
    lines = log_path.read_text(encoding="utf-8").strip().splitlines()
    records: list[dict[str, Any]] = []
    for line in lines[-limit:]:
        if line.strip():
            records.append(json.loads(line))
    return records


def build_timeline(audit_records: list[dict[str, Any]]) -> list[str]:
    timeline: list[str] = []
    for rec in audit_records:
        ts = rec.get("ts", "?")[:19]
        event = rec.get("event", "")
        workflow = rec.get("workflow", "")
        phase = rec.get("phase", "")
        detail = rec.get("detail", {})
        extra = ""
        if isinstance(detail, dict):
            if detail.get("outcome"):
                extra = f" — outcome={detail['outcome']}"
            elif detail.get("message"):
                extra = f" — {detail['message'][:60]}"
        timeline.append(f"- **{ts}** `{event}` {workflow} {phase}{extra}")
    return timeline


def generate_postmortem_draft(
    *,
    incident_id: str | None = None,
    audit_path=None,
    output_dir=None,
) -> tuple[str, str]:
    """Generate markdown postmortem; returns (path, content)."""
    out_dir = output_dir or POSTMORTEMS_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    audit = _read_audit_lines(path=audit_path)
    incidents = list_incidents()
    target = None
    if incident_id:
        target = next((i for i in incidents if i.id == incident_id), None)
    elif incidents:
        target = incidents[0]

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    slug = target.id if target else "general"
    filename = f"postmortem-{slug}-{now}.md"
    path = out_dir / filename

    title = target.title if target else "ARE Platform Incident"
    severity = target.severity if target else "unknown"
    service = target.service if target else "n/a"
    timeline = build_timeline(audit)

    lines = [
        f"# Postmortem: {title}",
        "",
        f"**Date:** {now}  ",
        f"**Severity:** {severity}  ",
        f"**Service:** {service}  ",
        f"**Incident ID:** {target.id if target else 'n/a'}  ",
        "",
        "## Summary",
        "",
        (target.description if target and target.description else "User impact and duration TBD."),
        "",
        "## Timeline",
        "",
    ]
    if timeline:
        lines.extend(timeline)
    else:
        lines.append("- No audit entries yet. Run SRE workflows to populate timeline.")

    lines.extend(
        [
            "",
            "## Root Cause",
            "",
            "_(5-whys analysis — fill in during review)_",
            "",
            "1. What happened?",
            "2. Why did it happen?",
            "3. Why was it not caught earlier?",
            "",
            "## Action Items",
            "",
            "| Owner | Action | Due |",
            "|-------|--------|-----|",
            "| platform-team | Add runbook step for recurrence | TBD |",
            "| platform-team | Improve alert threshold tuning | TBD |",
            "",
            "## Lessons Learned",
            "",
            "- Audit log captured workflow steps for replay.",
            "- Autonomy gates prevented unapproved destructive actions.",
            "",
        ]
    )

    content = "\n".join(lines)
    path.write_text(content, encoding="utf-8")
    return str(path), content
