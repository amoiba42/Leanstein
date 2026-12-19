"""Study 3 precision arm over three seeds (exploratory, prereg3/deviations.md 2026-12-18).

Same comparison as scripts/veribench/precision_arm.py (Qwen3.5-4B Q8_0 against Q4_K_M, cell by cell, and the code-row
minus proof-row estimate per precision), but over seeds 11, 23 and 37 of both precisions instead of seed 11 only.
Family score = mean over seeds of 'any instance solved', as everywhere else. Writes to --out, not results/study3.
Run with the study 3 code on the path:
    PYTHONPATH=/scratch/inesh/pig_vb/code PRL_PREREG=prereg3 python precision_3seeds.py \
        --q4 runs/s3-main-4b --q8 runs/s3-main-4b-q8,runs/s3-main-4b-q8-s23,runs/s3-main-4b-q8-s37 --out ...
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from prl.analysis import stats as S
from prl.analysis.report import _md_table, family_scores, load_runs
from prl.analysis.study2 import CODE_CELLS, PROOF_CELLS, _paired, cost_ratio_test, family_cost
from prl.config import study_config


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--q4", required=True)
    ap.add_argument("--q8", required=True)
    ap.add_argument("--kinds", default="mutant,natural")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    an = study_config()["analysis"]
    B, n_perm, rs = int(an["bootstrap"]), int(an["permutations"]), int(an["seed"])
    kinds = tuple(a.kinds.split(","))
    q4 = load_runs([Path(p) for p in a.q4.split(",")])
    q8 = load_runs([Path(p) for p in a.q8.split(",")])
    q4 = q4[(q4.split == "main") & (q4.model == "qwen3.5-4b")]
    q8 = q8[(q8.split == "main") & (q8.model == "qwen3.5-4b-q8")]
    seeds = {"q4": sorted(int(s) for s in q4.seed.unique()), "q8": sorted(int(s) for s in q8.seed.unique())}
    rows = []
    for c in (*CODE_CELLS, *PROOF_CELLS):
        s8, s4 = family_scores(q8, c, "qwen3.5-4b-q8", kinds), family_scores(q4, c, "qwen3.5-4b", kinds)
        fams = sorted(set(s8.index) & set(s4.index))
        x, y = s8.loc[fams].to_numpy(float), s4.loc[fams].to_numpy(float)
        d, lo, hi = S.cluster_bootstrap_diff(x, y, B=B, seed=rs)
        _, p = S.signflip_test(x, y, n_perm=n_perm, seed=rs, alternative="two-sided")
        rows.append({"cell": c, "families": len(fams), "rate_q8": float(x.mean()), "rate_q4": float(y.mean()),
                     "diff_q8_minus_q4": d, "ci95_lo": lo, "ci95_hi": hi, "p_two_sided": p})
    est = []
    for name, df, m in (("q8", q8, "qwen3.5-4b-q8"), ("q4", q4, "qwen3.5-4b")):
        fams, x, y = _paired(df, CODE_CELLS, PROOF_CELLS, m, kinds)
        h2 = cost_ratio_test(family_cost(df, CODE_CELLS, m, kinds), family_cost(df, PROOF_CELLS, m, kinds), B=B, seed=rs)
        est.append({"precision": name, "families": len(fams), "rate_code": float(x.mean()), "rate_proof": float(y.mean()),
                    "diff_code_minus_proof": float((x - y).mean()), "tps_code": h2["tps_code"],
                    "tps_proof": h2["tps_proof"], "ratio": h2["ratio"]})
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    cells, pe = pd.DataFrame(rows), pd.DataFrame(est)
    cells.to_csv(out / "precision.csv", index=False)
    pe.to_csv(out / "precision_estimates.csv", index=False)
    (out / "precision.md").write_text(
        f"# Study 3 precision arm over three seeds (Qwen3.5-4B, Q8_0 vs Q4_K_M; seeds q4 {seeds['q4']}, "
        f"q8 {seeds['q8']}; main split, kinds {a.kinds})\n\nExploratory, two-sided, unadjusted; 95% family-cluster "
        "bootstrap CI. Script: `scripts/veribench/precision_3seeds.py`.\n\n" + _md_table(cells)
        + "\n## Code row minus proof row per precision\n\n" + _md_table(pe), encoding="utf-8")
    print((out / "precision.md").read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
