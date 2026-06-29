"""Proves the loop machinery works without spending a single token.

We stub the agent: on the first call it returns a buggy solution (so we see the
loop iterate), on the second a correct one (so we see it halt). If this passes,
the verifier + stop-rule + feedback wiring is sound.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from shared import agent

BUGGY = '''
def to_roman(n):
    return "I" * n          # wrong: no subtractive notation, no validation

def from_roman(s):
    return len(s)
'''

CORRECT = '''
_VALUES = [(1000,"M"),(900,"CM"),(500,"D"),(400,"CD"),(100,"C"),(90,"XC"),
           (50,"L"),(40,"XL"),(10,"X"),(9,"IX"),(5,"V"),(4,"IV"),(1,"I")]

def to_roman(n):
    if not isinstance(n, int) or isinstance(n, bool) or not 1 <= n <= 3999:
        raise ValueError("out of range")
    out = []
    for v, sym in _VALUES:
        while n >= v:
            out.append(sym); n -= v
    return "".join(out)

def from_roman(s):
    if not isinstance(s, str) or not s:
        raise ValueError("empty")
    i = total = 0
    for v, sym in _VALUES:
        while s[i:i+len(sym)] == sym:
            total += v; i += len(sym)
    if i != len(s) or to_roman(total) != s:
        raise ValueError("malformed")
    return total
'''


def test_stage1_converges(monkeypatch):
    calls = {"n": 0}

    def fake_backend(prompt, system, max_tokens):
        calls["n"] += 1
        body = BUGGY if calls["n"] == 1 else CORRECT
        return f"```python\n{body}\n```"

    agent.set_backend(fake_backend)
    sys.path.insert(0, str(ROOT / "stage1_guardrails"))
    import importlib
    run = importlib.import_module("run")

    # patch the stage's own references that were imported at module load
    monkeypatch.setattr(run, "ask", agent.ask)
    run.main()

    passed, _ = run.run_tests()
    assert passed
    assert calls["n"] >= 2  # it had to iterate at least once
