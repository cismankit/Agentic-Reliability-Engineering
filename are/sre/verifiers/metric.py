"""Metric threshold verifier (reads simulated metric files)."""
from __future__ import annotations

import json
import pathlib
from typing import Any

from are.sre.verifiers.base import VerifierResult, register


@register("metric")
def verify_metric_threshold(spec: dict[str, Any], context: dict[str, Any]) -> VerifierResult:
    path = pathlib.Path(spec.get("file", ""))
    if not path.is_absolute():
        root = context.get("root")
        if root:
            path = pathlib.Path(root) / path
    if not path.exists():
        return VerifierResult(False, f"metric file not found: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    metric = spec.get("metric", "")
    threshold = float(spec.get("threshold", 0))
    op = spec.get("op", "lte")
    value = float(data.get(metric, float("nan")))
    ops = {
        "lte": value <= threshold,
        "lt": value < threshold,
        "gte": value >= threshold,
        "gt": value > threshold,
        "eq": value == threshold,
    }
    passed = ops.get(op, False)
    msg = f"{metric}={value} {op} {threshold}"
    return VerifierResult(passed, msg, {"value": value, "metric": metric})
