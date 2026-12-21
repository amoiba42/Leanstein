"""Study 5, exploratory: the 35B cascade over seeds 11, 23 and 37 (prereg5/deviations.md, 2026-12-19).

Run from the study 5 code folder (PRL_PREREG=prereg5):
  python jobs/study5_35b_3seeds.py --k runs --study3 /abs/pig_vb/code/runs
(copied into the folder's jobs/, so that its frozen scripts/ stay unchanged)
Compares K (runs/s5-35b-s{11,23,37}) with study 3's 35B cells of the same seeds; writes results/study5_35b_3seeds/.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from prl.analysis import stats as S  # noqa: E402
from prl.analysis.report import load_runs  # noqa: E402
from prl.analysis.study2 import _paired, cost_ratio_test, family_cost, noninferiority  # noqa: E402

M = "qwen3.5-35b-a3b"
KINDS = ("mutant", "natural")
B, N_PERM, SEED, MARGIN = 10000, 100000, 99, 0.05


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", default="runs")
    ap.add_argument("--study3", required=True)
    a = ap.parse_args()
    k = load_runs([Path(a.k) / f"s5-35b-s{s}" for s in (11, 23, 37)])
    s3 = load_runs([Path(a.study3) / d for d in ("s3-main-35b", "s3-main-35b-s23", "s3-main-35b-s37")])
    df = pd.concat([k[(k.condition == "K")], s3[s3.condition.isin(["Cn", "Cf", "Pn", "Pf"])]], ignore_index=True)
    df = df[(df.split == "main") & (df.model == M)]
    rows = []
    f, x, y = _paired(df, ("K",), ("Pn", "Pf"), M, KINDS)
    ni = noninferiority(x, y, MARGIN, B=B, n_perm=N_PERM, seed=SEED)
    c = cost_ratio_test(family_cost(df, ("K",), M, KINDS), family_cost(df, ("Pn", "Pf"), M, KINDS), B=B, seed=SEED)
    rows.append({"contrast": "K - proof row", "families": len(f), "rate_x": float(x.mean()), "rate_y": float(y.mean()),
                 "diff": ni["diff"], "ci_lo": ni["ci90_lo"], "ci_hi": ni["ci90_hi"], "ci": "90%",
                 "p": ni["p_noninf"], "token_ratio": c["ratio"], "ratio_lo": c["ratio_ci95_lo"],
                 "ratio_hi": c["ratio_ci95_hi"]})
    for name, ys in (("K - code row", ("Cn", "Cf")), ("K - Pf", ("Pf",))):
        f2, u, v = _paired(df, ("K",), ys, M, KINDS)
        d, lo, hi = S.cluster_bootstrap_diff(u, v, B=B, seed=SEED, level=0.95)
        _, p = S.signflip_test(u, v, n_perm=N_PERM, seed=SEED, alternative="two-sided")
        cc = cost_ratio_test(family_cost(df, ("K",), M, KINDS), family_cost(df, ys, M, KINDS), B=B, seed=SEED)
        rows.append({"contrast": name, "families": len(f2), "rate_x": float(u.mean()), "rate_y": float(v.mean()),
                     "diff": d, "ci_lo": lo, "ci_hi": hi, "ci": "95%", "p": p, "token_ratio": cc["ratio"],
                     "ratio_lo": cc["ratio_ci95_lo"], "ratio_hi": cc["ratio_ci95_hi"]})
    km = df[df.condition == "K"]
    succ = km[km.success]
    out = ROOT / "results" / "study5_35b_3seeds"
    out.mkdir(parents=True, exist_ok=True)
    t = pd.DataFrame(rows)
    t.to_csv(out / "summary.csv", index=False, lineterminator="\n")
    (out / "summary.md").write_text(
        "# Study 5, 35B cascade over seeds 11, 23 and 37 (exploratory; prereg5/deviations.md)\n\n"
        f"K runs: {len(km)}, successes: {int(km.success.sum())}, model-proved: {int((succ.proof_source == 'model').sum())}\n\n"
        + t.to_csv(index=False, lineterminator="\n"), encoding="utf-8", newline="\n")
    print(t.to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
