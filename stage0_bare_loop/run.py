"""STAGE 0 — THE BARE LOOP.  This is the `while`.

    while not done:
        ask the agent
        write what it returns

That's it. No verification, no memory, no decomposition. The agent decides
for itself when to stop. This is the primitive Geoffrey Huntley named "Ralph":
a coding agent in a plain loop. It is, in his words, deterministically bad in
an undeterministic world.

Run it and watch the failure mode: it will happily declare victory while the
tests are red, because nothing here ever checks. That missing check is Stage 1.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from shared.agent import ask, extract_code, write_file  # noqa: F401 — re-exported for tests
from shared.runner import LoopEvent, run_stage0

MAX_ITERATIONS = 3


def _print_event(event: LoopEvent) -> None:
    if event.kind == "iteration_start":
        print(f"\n=== iteration {event.iteration} ===")
    elif event.kind == "code_written":
        print(f"wrote {event.lines} lines to solution.py")
    elif event.kind == "no_code":
        print("agent returned no code block")
    elif event.kind == "finished":
        print(f"\n{event.message}")


def main() -> None:
    for event in run_stage0(max_iterations=MAX_ITERATIONS):
        _print_event(event)


if __name__ == "__main__":
    main()
