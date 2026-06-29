"""Environment config and backend health checks for CLI and UI."""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass


@dataclass(frozen=True)
class AgentConfig:
    backend: str
    model: str
    ollama_base_url: str
    openai_base_url: str | None


@dataclass(frozen=True)
class BackendStatus:
    reachable: bool
    message: str
    models: tuple[str, ...] = ()


def get_config() -> AgentConfig:
    return AgentConfig(
        backend=os.environ.get("AGENT_BACKEND", "ollama"),
        model=os.environ.get("AGENT_MODEL", "gemma4:latest"),
        ollama_base_url=os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/"),
        openai_base_url=os.environ.get("OPENAI_BASE_URL"),
    )


def check_backend_status(config: AgentConfig | None = None) -> BackendStatus:
    """Return whether the configured backend appears reachable."""
    config = config or get_config()
    backend = config.backend.lower()

    if backend == "anthropic":
        key = os.environ.get("ANTHROPIC_API_KEY", "")
        if key:
            return BackendStatus(True, "ANTHROPIC_API_KEY is set")
        return BackendStatus(False, "ANTHROPIC_API_KEY is not set")

    if backend in ("ollama", "openai", "lmstudio"):
        base = config.openai_base_url or f"{config.ollama_base_url}/v1"
        url = f"{base.rstrip('/')}/models"
        try:
            req = urllib.request.Request(url, headers={"Authorization": "Bearer ollama"})
            with urllib.request.urlopen(req, timeout=3) as resp:
                if resp.status != 200:
                    return BackendStatus(False, f"HTTP {resp.status} from {url}")
                body = json.loads(resp.read().decode())
                models = tuple(m.get("id", "") for m in body.get("data", []))
                return BackendStatus(True, f"reachable at {base}", models)
        except urllib.error.URLError as exc:
            return BackendStatus(False, str(exc.reason if hasattr(exc, "reason") else exc))
        except Exception as exc:  # noqa: BLE001 — surface any network/parse error to the UI
            return BackendStatus(False, str(exc))

    return BackendStatus(False, f"unknown backend {backend!r}")
