# The task

Every stage tries to solve the same small, *checkable* problem so the only
thing that changes between stages is the control flow around the agent.

**Roman numeral conversion** — `to_roman(int) -> str` and `from_roman(str) -> int`,
with a round-trip property and real edge cases (subtractive notation, validation).

- `solution_stub.py` — the empty starting point (raises `NotImplementedError`)
- `solution.py` — the live file the agent writes (resets from the stub each run)
- `test_solution.py` — the verifier; this file defines "done"

Run the tests directly: `python -m pytest task/ -q`
