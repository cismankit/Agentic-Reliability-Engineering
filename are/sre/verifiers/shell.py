"""Shell exit-code verifier."""
from __future__ import annotations

import subprocess
from typing import Any

from are.sre.verifiers.base import VerifierResult, register


@register("shell")
def verify_shell(spec: dict[str, Any], context: dict[str, Any]) -> VerifierResult:
    command = spec.get("command", "")
    if not command:
        return VerifierResult(False, "shell verifier missing command")
    expect_code = int(spec.get("expect_exit", 0))
    cwd = spec.get("cwd")
    proc = subprocess.run(
        command,
        shell=True,
        capture_output=True,
        text=True,
        cwd=cwd,
    )
    passed = proc.returncode == expect_code
    msg = (
        f"exit {proc.returncode} (expected {expect_code})"
        if passed
        else f"exit {proc.returncode}, expected {expect_code}: {proc.stderr.strip()}"
    )
    return VerifierResult(
        passed,
        msg,
        {"stdout": proc.stdout, "stderr": proc.stderr, "exit_code": proc.returncode},
    )
