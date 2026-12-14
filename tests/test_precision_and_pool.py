"""Study 3 precision arm on synthetic runs: known cell differences come out exactly."""
import importlib.util
from pathlib import Path

from tests.test_study2_analysis import _runs

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("prec", ROOT / "scripts/veribench/precision_arm.py")
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)
AN = {"bootstrap": 500, "permutations": 500, "seed": 99}


def test_precision_arm_recovers_known_cell_differences():
    tok = dict.fromkeys(("Cn", "Cf", "Pn", "Pf"), 1000)
    q4 = _runs(dict(Cn=0.3, Cf=0.3, Pn=0.2, Pf=0.2), tok, seeds=(11, 23), model="qwen3.5-4b")
    q8 = _runs(dict(Cn=0.5, Cf=0.3, Pn=0.2, Pf=0.1), tok, seeds=(11,), model="qwen3.5-4b-q8")
    cells, est = P.precision_tables(q4, q8, ("mutant",), AN, seed=11)
    d = dict(zip(cells.cell, cells.diff_q8_minus_q4, strict=True))
    r8 = q8[q8.condition == "Cn"].groupby("family_id").success.max().mean()
    r4 = q4[(q4.condition == "Cn") & (q4.seed == 11)].groupby("family_id").success.max().mean()
    assert abs(d["Cn"] - (r8 - r4)) < 1e-12 and d["Cn"] > 0
    assert abs(d["Cf"]) < 1e-12 and abs(d["Pn"]) < 1e-12 and d["Pf"] < 0
    assert set(cells.families) == {60}
    assert list(est.precision) == ["q8", "q4 (seed 11)"]
