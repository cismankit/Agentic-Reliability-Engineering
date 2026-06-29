"""HTTP health verifier."""
from __future__ import annotations

import urllib.error
import urllib.request
from typing import Any

from are.sre.verifiers.base import VerifierResult, register


@register("http")
def verify_http(spec: dict[str, Any], context: dict[str, Any]) -> VerifierResult:
    url = spec.get("url", "")
    if not url:
        return VerifierResult(False, "http verifier missing url")
    expect_status = int(spec.get("expect_status", 200))
    timeout = float(spec.get("timeout", 3))
    optional = bool(spec.get("optional", False))
    try:
        req = urllib.request.Request(url, method=spec.get("method", "GET"))
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = resp.status
            passed = status == expect_status
            return VerifierResult(
                passed,
                f"HTTP {status}" + ("" if passed else f", expected {expect_status}"),
                {"status": status},
            )
    except urllib.error.HTTPError as exc:
        if optional:
            return VerifierResult(True, f"optional check skipped: HTTP {exc.code}")
        passed = exc.code == expect_status
        return VerifierResult(
            passed,
            f"HTTP {exc.code}" + ("" if passed else f", expected {expect_status}"),
            {"status": exc.code},
        )
    except Exception as exc:  # noqa: BLE001 — surface connection errors to operator
        if optional:
            return VerifierResult(True, f"optional check skipped: {exc}")
        return VerifierResult(False, str(exc))
