"""The single model call every stage shares.

One job: turn a prompt into text, then pull code out of it and write it to disk.
All the plumbing lives here so the stage scripts stay about *control flow* —
the while, the if, the state, the decomposition — and nothing else.

Backend defaults to a local Ollama instance (OpenAI-compatible API). Set
``AGENT_BACKEND=anthropic`` to use the Anthropic Messages API instead.
Stages only touch ``ask()``, so swapping in a stub for tests stays trivial.
"""
from __future__ import annotations

import os
import re

DEFAULT_BACKEND = os.environ.get("AGENT_BACKEND", "ollama")
DEFAULT_MODEL = os.environ.get("AGENT_MODEL", "gemma4:latest")
OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")

# Tests and demos can replace this with a function that returns canned text,
# so you can exercise the loop with zero tokens. See tests/test_wiring.py.
_BACKEND = None


def _anthropic_backend(prompt: str, system: str, max_tokens: int) -> str:
    import anthropic  # imported lazily so `--help` etc. work without the dep

    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment
    msg = client.messages.create(
        model=DEFAULT_MODEL,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": prompt}],
    )
    return "".join(b.text for b in msg.content if b.type == "text")


def _openai_compatible_backend(prompt: str, system: str, max_tokens: int) -> str:
    from openai import OpenAI

    base_url = os.environ.get("OPENAI_BASE_URL")
    if not base_url:
        base_url = f"{OLLAMA_BASE_URL}/v1"

    client = OpenAI(
        base_url=base_url,
        api_key=os.environ.get("OPENAI_API_KEY", "ollama"),
    )
    msg = client.chat.completions.create(
        model=DEFAULT_MODEL,
        max_tokens=max_tokens,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
    )
    return msg.choices[0].message.content or ""


def _resolve_backend():
    if _BACKEND is not None:
        return _BACKEND
    backend = DEFAULT_BACKEND.lower()
    if backend == "anthropic":
        return _anthropic_backend
    if backend in ("ollama", "openai", "lmstudio"):
        return _openai_compatible_backend
    raise ValueError(
        f"unknown AGENT_BACKEND={backend!r}; use ollama, openai, lmstudio, or anthropic"
    )


def set_backend(fn) -> None:
    """Override the model call (used by tests to run the loop offline)."""
    global _BACKEND
    _BACKEND = fn


def ask(prompt: str, system: str | None = None, max_tokens: int = 4096) -> str:
    system = system or "You are a precise Python engineer. Do exactly what is asked."
    return _resolve_backend()(prompt, system, max_tokens)


_CODE_BLOCK = re.compile(r"```(?:python)?\s*\n(.*?)```", re.DOTALL)


def extract_code(text: str) -> str | None:
    """Return the last fenced code block, or None if the model returned prose only."""
    blocks = _CODE_BLOCK.findall(text)
    return blocks[-1].strip() if blocks else None


def write_file(path: str, content: str) -> None:
    with open(path, "w") as f:
        f.write(content.rstrip() + "\n")
