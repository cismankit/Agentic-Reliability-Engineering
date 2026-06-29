"""Shared stage runners that yield iteration events for CLI and UI streaming."""
from __future__ import annotations

import pathlib
import subprocess
import sys
from dataclasses import dataclass
from typing import Iterator, Literal

ROOT = pathlib.Path(__file__).resolve().parent.parent

from shared.agent import ask, extract_code, write_file
from shared.task_spec import SOLUTION, build_prompt, reset_solution

StageName = Literal["stage0", "stage1"]

DEFAULT_MAX_ITERATIONS: dict[StageName, int] = {"stage0": 3, "stage1": 6}


@dataclass(frozen=True)
class LoopEvent:
    kind: str
    iteration: int = 0
    max_iterations: int = 0
    lines: int = 0
    passed: bool | None = None
    test_output: str = ""
    message: str = ""


def run_tests() -> tuple[bool, str]:
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "task/", "-q"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    return proc.returncode == 0, proc.stdout + proc.stderr


def read_solution() -> str:
    return SOLUTION.read_text() if SOLUTION.exists() else ""


def run_stage0(max_iterations: int | None = None) -> Iterator[LoopEvent]:
    """Stage 0 — bare loop: ask, write, repeat. No verification."""
    max_iterations = max_iterations or DEFAULT_MAX_ITERATIONS["stage0"]
    reset_solution()
    for i in range(1, max_iterations + 1):
        yield LoopEvent("iteration_start", iteration=i, max_iterations=max_iterations)
        reply = ask(build_prompt())
        code = extract_code(reply)
        if code:
            write_file(str(SOLUTION), code)
            yield LoopEvent("code_written", iteration=i, lines=len(code.splitlines()))
        else:
            yield LoopEvent("no_code", iteration=i)
    yield LoopEvent(
        "finished",
        message="bare loop finished. (Did it actually pass? Stage 0 never checked.)",
    )


def run_stage1(max_iterations: int | None = None) -> Iterator[LoopEvent]:
    """Stage 1 — verifier + stop rule + feedback until tests pass or cap hit."""
    max_iterations = max_iterations or DEFAULT_MAX_ITERATIONS["stage1"]
    reset_solution()
    test_output: str | None = None
    for i in range(1, max_iterations + 1):
        yield LoopEvent("iteration_start", iteration=i, max_iterations=max_iterations)
        code = extract_code(ask(build_prompt(test_output)))
        if code:
            write_file(str(SOLUTION), code)
            yield LoopEvent("code_written", iteration=i, lines=len(code.splitlines()))
        else:
            yield LoopEvent("no_code", iteration=i)

        passed, test_output = run_tests()
        yield LoopEvent(
            "tests_run",
            iteration=i,
            passed=passed,
            test_output=test_output,
        )
        if passed:
            yield LoopEvent(
                "converged",
                iteration=i,
                message=f"all tests green after {i} iteration(s). loop halts.",
            )
            return
        yield LoopEvent(
            "tests_red",
            iteration=i,
            message="tests red — feeding failures back to the agent",
        )

    yield LoopEvent(
        "cap_reached",
        max_iterations=max_iterations,
        message=(
            f"hit the {max_iterations}-iteration cap without converging. "
            "the cap is the other half of halting: a loop must be able to give up."
        ),
    )


def run_stage(
    stage: StageName,
    max_iterations: int | None = None,
) -> Iterator[LoopEvent]:
    if stage == "stage0":
        yield from run_stage0(max_iterations)
    elif stage == "stage1":
        yield from run_stage1(max_iterations)
    else:
        raise ValueError(f"unknown stage {stage!r}; use stage0 or stage1")
