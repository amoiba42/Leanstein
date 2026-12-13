"""Cohen's kappa in the blinded-audit scorer, against hand-computed values."""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("sb", Path(__file__).parents[1] / "scripts/audit/score_blind.py")
SB = importlib.util.module_from_spec(spec)
spec.loader.exec_module(SB)


def test_kappa_known_values():
    # 2x2 table yes/yes 20, yes/no 5, no/yes 10, no/no 15: po = 0.7, pe = (25*30 + 25*20)/2500 = 0.5 -> 0.4
    a = ["yes"] * 25 + ["no"] * 25
    b = ["yes"] * 20 + ["no"] * 5 + ["yes"] * 10 + ["no"] * 15
    assert abs(SB.kappa(a, b) - 0.4) < 1e-12
    assert SB.kappa(["no"] * 10, ["no"] * 10) is None          # no variance: undefined
    assert SB.kappa(["yes", "no"] * 5, ["yes", "no"] * 5) == 1.0


def test_fleiss_known_values():
    # 3 raters, 4 items: (y,y,y) (n,n,n) (y,y,n) (y,n,n). P_i = 1, 1, 1/3, 1/3 -> P_bar = 2/3; p_yes = 6/12 = 0.5,
    # Pe = 0.25 + 0.25 = 0.5 -> kappa = (2/3 - 1/2) / (1/2) = 1/3
    r = [["yes", "no", "yes", "yes"], ["yes", "no", "yes", "no"], ["yes", "no", "no", "no"]]
    assert abs(SB.fleiss(r) - 1 / 3) < 1e-12
    assert SB.fleiss([["no"] * 5] * 3) is None                  # no variance: undefined
    assert SB.fleiss([["yes", "no"] * 3] * 3) == 1.0
