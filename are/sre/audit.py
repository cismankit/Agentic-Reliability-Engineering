"""Append-only audit log for SRE workflow actions."""
from __future__ import annotations

import json
import pathlib
from datetime import datetime, timezone
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
DEFAULT_AUDIT_PATH = ROOT / "logs" / "are_audit.jsonl"


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def append_audit(
    event: str,
    workflow_id: str,
    *,
    phase: str = "",
    detail: dict[str, Any] | None = None,
    path: pathlib.Path | None = None,
) -> pathlib.Path:
    """Append one JSON line to the audit log."""
    log_path = path or DEFAULT_AUDIT_PATH
    log_path.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "ts": _now_iso(),
        "event": event,
        "workflow": workflow_id,
        "phase": phase,
        "detail": detail or {},
    }
    with log_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, default=str) + "\n")
    return log_path


def read_recent(path: pathlib.Path | None = None, limit: int = 20) -> list[dict[str, Any]]:
    log_path = path or DEFAULT_AUDIT_PATH
    if not log_path.exists():
        return []
    lines = log_path.read_text(encoding="utf-8").strip().splitlines()
    records: list[dict[str, Any]] = []
    for line in lines[-limit:]:
        if line.strip():
            records.append(json.loads(line))
    return records
