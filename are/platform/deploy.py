"""Simulate a deploy by bumping the version file."""
from __future__ import annotations

import hashlib
from datetime import datetime, timezone

from are.platform.paths import DEPLOY_VERSION


def simulate_deploy(version: str | None = None) -> dict[str, str]:
    DEPLOY_VERSION.parent.mkdir(parents=True, exist_ok=True)
    if version is None:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
        digest = hashlib.sha256(stamp.encode()).hexdigest()[:8]
        version = f"demo-{stamp}-{digest}"
    DEPLOY_VERSION.write_text(f"{version}\n", encoding="utf-8")
    return {"version": version, "path": str(DEPLOY_VERSION)}


def current_version() -> str:
    if not DEPLOY_VERSION.exists():
        return "none"
    return DEPLOY_VERSION.read_text(encoding="utf-8").strip()
