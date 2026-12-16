"""Statistics of the VeriBench audit scorer (scripts/audit/score_veribench.py)."""
import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location(
    "score_veribench", Path(__file__).resolve().parents[1] / "scripts" / "audit" / "score_veribench.py")
sv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sv)


def test_zero_flagged_upper_bound_is_rule_of_three_scale():
    assert sv.upper_one_sided(0, 54) == pytest.approx(1 - 0.05 ** (1 / 54))
    assert sv.upper_one_sided(0, 126) == pytest.approx(0.0235, abs=1e-4)
    assert abs(sv.upper_one_sided(0, 300) - 3 / 300) < 0.0005


def test_clopper_pearson_known_value():
    lo, hi = sv.cp_interval(1, 60)
    assert lo == pytest.approx(0.000422, abs=2e-6)
    assert hi == pytest.approx(0.0894, abs=2e-4)
    assert sv.cp_interval(0, 10)[0] == 0.0


def test_gwet_ac1_stays_high_when_kappa_collapses():
    # three raters, 100 items, all "no" except one item where one rater says "yes"
    x = [["no"] * 100 for _ in range(3)]
    x[0][7] = "yes"
    assert sv.gwet_ac1(x) > 0.99
    assert sv.fleiss(x) < 0.1


def test_gwet_ac1_perfect_and_fleiss_undefined():
    x = [["no"] * 20 for _ in range(3)]
    assert sv.gwet_ac1(x) == pytest.approx(1.0)
    assert sv.fleiss(x) is None
