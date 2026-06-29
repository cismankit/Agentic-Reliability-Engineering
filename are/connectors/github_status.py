"""GitHub commit status connector for deploy_verify workflow."""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any

from are.connectors.base import Connector, DeliveryResult
from are.platform.events import PlatformEvent


class GitHubStatusConnector(Connector):
    kind = "github_status"

    def supports(self, event_type: str) -> bool:
        return event_type in ("workflow.completed", "connector.test")

    def _token(self) -> str:
        return str(self.config.get("token") or os.environ.get("GITHUB_TOKEN", ""))

    def deliver(self, event: PlatformEvent) -> DeliveryResult:
        if not self.enabled:
            return DeliveryResult(self.id, False, "connector disabled")

        token = self._token()
        repo = self.config.get("repo") or os.environ.get("GITHUB_REPO", "")
        sha = self.config.get("sha") or os.environ.get("GITHUB_SHA", "")

        if not token or not repo or not sha:
            return DeliveryResult(self.id, False, "GITHUB_TOKEN, repo, and sha required")

        if event.type == "connector.test":
            state, description = "pending", "ARE connector test"
        elif event.type == "workflow.completed":
            passed = event.payload.get("passed", False)
            workflow = event.payload.get("workflow", "workflow")
            state = "success" if passed else "failure"
            description = f"{workflow}: {'passed' if passed else 'failed'}"
        else:
            return DeliveryResult(self.id, False, f"unsupported event {event.type}")

        url = f"https://api.github.com/repos/{repo}/statuses/{sha}"
        body = json.dumps(
            {
                "state": state,
                "description": description[:140],
                "context": self.config.get("context", "are/deploy_verify"),
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=body,
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "Content-Type": "application/json",
                "User-Agent": "ARE-Connector",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                return DeliveryResult(self.id, True, f"status {state}", {"status_code": resp.getcode()})
        except urllib.error.HTTPError as exc:
            return DeliveryResult(self.id, False, f"HTTP {exc.code}")
        except Exception as exc:  # noqa: BLE001
            return DeliveryResult(self.id, False, str(exc))

    def status(self) -> dict[str, Any]:
        s = super().status()
        s["repo"] = self.config.get("repo") or os.environ.get("GITHUB_REPO", "")
        s["token_configured"] = bool(self._token())
        s["sha_configured"] = bool(self.config.get("sha") or os.environ.get("GITHUB_SHA", ""))
        return s
