"""The verifier. In loop engineering this file, not the model, is the bottleneck:
it defines what 'done' means. The loop has no opinion the tests don't encode.
"""
import pytest

from task.solution import to_roman, from_roman

KNOWN = {
    1: "I", 4: "IV", 9: "IX", 14: "XIV", 40: "XL", 90: "XC",
    400: "CD", 900: "CM", 2024: "MMXXIV", 3999: "MMMCMXCIX",
}


@pytest.mark.parametrize("n,roman", KNOWN.items())
def test_to_roman(n, roman):
    assert to_roman(n) == roman


@pytest.mark.parametrize("n,roman", KNOWN.items())
def test_from_roman(n, roman):
    assert from_roman(roman) == n


def test_round_trip():
    for n in range(1, 4000):
        assert from_roman(to_roman(n)) == n


@pytest.mark.parametrize("bad", [0, -1, 4000, 3.5, "x"])
def test_to_roman_rejects_bad_input(bad):
    with pytest.raises(ValueError):
        to_roman(bad)


@pytest.mark.parametrize("bad", ["", "IIII", "VV", "abc", "IL"])
def test_from_roman_rejects_bad_input(bad):
    with pytest.raises(ValueError):
        from_roman(bad)
