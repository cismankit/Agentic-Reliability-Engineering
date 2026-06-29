"""Pytest verifier — reuses the roman-numeral task tests or custom paths."""
from __future__ import annotations

import pathlib
import subprocess
import sys
from typing import Any

from are.sre.verifiers.base import VerifierResult, register


@register("pytest")
def verify_pytest(spec: dict[str, Any], context: dict[str, Any]) -> VerifierResult:
    target = spec.get("path", "task/")
    root = pathlib.Path(context.get("root", "."))
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", target, "-q"],
        cwd=root,
        capture_output=True,
        text=True,
    )
    passed = proc.returncode == 0
    output = (proc.stdout + proc.stderr).strip()
    return VerifierResult(
        passed,
        "pytest passed" if passed else "pytest failed",
        {"output": output, "exit_code": proc.returncode},
    )
