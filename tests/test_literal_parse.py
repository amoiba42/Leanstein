"""parse_value is the inverse of render on every supported type (used for VeriBench visible inputs)."""
import random

import pytest

from prl.testgen import literals as L

TYPES = ["Nat", "Int", "Bool", "String", "Char", "List Nat", "List Int", "Array Int", "Option Nat",
         "List String", "(Nat × Int)", "List (Nat × Bool)", "Option (List Int)"]


@pytest.mark.parametrize("ty", TYPES)
def test_roundtrip_random_values(ty):
    t = L.parse_type(ty)
    rng = random.Random(7)
    for _ in range(200):
        v = L.random_value(t, rng)
        if t.head == "Prod":
            v = list(v)
        assert L.parse_value(t, L.render(t, v)) == (v if not isinstance(v, tuple) else list(v))


def test_veribench_style_literals():
    assert L.parse_value(L.parse_type("Int"), "(-12)") == -12
    assert L.parse_value(L.parse_type("Nat"), "42") == 42
    assert L.parse_value(L.parse_type("List Nat"), "[2, 4, 6]") == [2, 4, 6]
    assert L.parse_value(L.parse_type("String"), '"o| .|"') == "o| .|"
    with pytest.raises(L.LiteralError):
        L.parse_value(L.parse_type("Nat"), "(-1)")
    with pytest.raises(L.LiteralError):
        L.parse_value(L.parse_type("Nat"), "U32Max")
