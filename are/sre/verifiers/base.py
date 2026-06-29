"""Verifier base types and dispatcher."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

VerifierFn = Callable[[dict[str, Any], dict[str, Any]], "VerifierResult"]


@dataclass(frozen=True)
class VerifierResult:
    passed: bool
    message: str
    detail: dict[str, Any] | None = None


_REGISTRY: dict[str, VerifierFn] = {}


def register(name: str) -> Callable[[VerifierFn], VerifierFn]:
    def decorator(fn: VerifierFn) -> VerifierFn:
        _REGISTRY[name] = fn
        return fn

    return decorator


def run_verifier(
    spec: dict[str, Any],
    context: dict[str, Any],
) -> VerifierResult:
    vtype = spec.get("type", "")
    fn = _REGISTRY.get(vtype)
    if fn is None:
        return VerifierResult(False, f"unknown verifier type {vtype!r}")
    return fn(spec, context)
