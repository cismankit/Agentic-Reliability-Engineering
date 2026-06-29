"""STAGE 1 — ADD THE `if`.  Now it's a real loop, not just repetition.

Three things turn Stage 0 into something that converges:
  1. backpressure  — run the tests after every iteration
  2. a stop rule   — exit the moment they pass
  3. a feedback path — hand the failures back to the agent next turn

This is the whole lesson of loop engineering compressed into one file: the
verifier is the bottleneck, not the model. A model grading its own homework
always gives itself an A, so the tests have to be the judge.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from shared.agent import ask, extract_code, write_file  # noqa: F401 — re-exported for tests
from shared.runner import LoopEvent, run_stage1, run_tests

MAX_ITERATIONS = 6


def _print_event(event: LoopEvent) -> None:
    if event.kind == "iteration_start":
        print(f"\n=== iteration {event.iteration} ===")
    elif event.kind == "tests_red":
        print(event.message)
    elif event.kind == "converged":
        print(event.message)
    elif event.kind == "cap_reached":
        print(f"\n{event.message}")


def main() -> None:
    for event in run_stage1(max_iterations=MAX_ITERATIONS):
        _print_event(event)


if __name__ == "__main__":
    main()
