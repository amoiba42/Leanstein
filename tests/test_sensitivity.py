"""scripts/sensitivity.py: the set-level bootstrap and the token-ratio helper on hand-checkable inputs."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import sensitivity as SE  # noqa: E402


def test_vb_set_reads_the_set_from_the_family_id():
    assert SE.vb_set("vb__finance_set_real__my_drawdown_bps") == "finance_set_real"


def test_set_bootstrap_constant_difference_gives_a_point_interval():
    fams = [f"vb__set{i % 3}__f{i}" for i in range(12)]
    lo, hi = SE.set_bootstrap(fams, np.full(12, 0.25), B=200, seed=1)
    assert lo == hi == 0.25


def test_set_bootstrap_is_wider_than_family_bootstrap_when_sets_differ():
    # two sets with opposite effects: resampling sets moves the mean far more than resampling families
    fams = [f"vb__a__f{i}" for i in range(20)] + [f"vb__b__f{i}" for i in range(20)]
    d = np.r_[np.full(20, 0.2), np.full(20, -0.2)] + np.random.default_rng(0).normal(0, 0.01, 40)
    slo, shi = SE.set_bootstrap(fams, d, B=2000, seed=1)
    flo, fhi = np.quantile([d[np.random.default_rng(s).integers(0, 40, 40)].mean() for s in range(2000)], [.05, .95])
    assert shi - slo > 2 * (fhi - flo)


def test_ratio_ci_point_value():
    fc = pd.DataFrame({"tokens": [100, 300], "succ": [1, 1]}, index=["f1", "f2"])
    fp = pd.DataFrame({"tokens": [400, 400], "succ": [1, 1]}, index=["f1", "f2"])
    v, lo, hi = SE.ratio_ci(fc, fp, "tokens", "succ", B=500, seed=1)
    assert v == 0.5 and lo <= v <= hi
