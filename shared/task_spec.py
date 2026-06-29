"""The task every stage tries to solve, plus the prompt that frames it.

The task is deliberately small and *checkable*: Roman numeral conversion with
a round-trip property and real edge cases (subtractive notation, validation).
Small enough that the control flow is the star; tricky enough that a naive
first pass usually fails, so you actually watch the loop iterate.
"""
from __future__ import annotations

import pathlib
import shutil

HERE = pathlib.Path(__file__).resolve().parent.parent
SOLUTION = HERE / "task" / "solution.py"
STUB = HERE / "task" / "solution_stub.py"

TASK_SPEC = """\
Implement two functions in a single module:

    to_roman(n: int) -> str
        Convert an integer 1..3999 to a Roman numeral (uppercase).
        Use subtractive notation: 4 -> "IV", 9 -> "IX", 40 -> "XL",
        90 -> "XC", 400 -> "CD", 900 -> "CM".
        Raise ValueError for n outside 1..3999 or non-int input.

    from_roman(s: str) -> int
        Convert a valid Roman numeral string back to an integer.
        Raise ValueError for malformed input.

    Property: for every n in 1..3999, from_roman(to_roman(n)) == n.
"""


def reset_solution() -> None:
    """Start each run from the empty stub so stages are reproducible."""
    shutil.copyfile(STUB, SOLUTION)


def _read(path: pathlib.Path) -> str:
    return path.read_text() if path.exists() else ""


def build_prompt(test_output: str | None = None) -> str:
    current = _read(SOLUTION).strip() or "# (empty — nothing implemented yet)"
    prompt = (
        "Implement the following Python module.\n\n"
        f"SPEC:\n{TASK_SPEC}\n"
        f"CURRENT CONTENTS of solution.py:\n```python\n{current}\n```\n"
    )
    if test_output:
        prompt += (
            "\nThe test suite is FAILING. Here is the output:\n"
            f"```\n{test_output.strip()}\n```\n"
            "Fix the module so every test passes.\n"
        )
    prompt += (
        "\nReturn the COMPLETE module as one ```python code block. "
        "No explanation before or after."
    )
    return prompt
