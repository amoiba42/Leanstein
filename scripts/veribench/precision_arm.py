"""Study 3 precision arm (secondary, prereg3/analysis_plan.md): Qwen3.5-4B at 8 bits (Q8_0) vs the same model at
4 bits (Q4_K_M), seed 11, cells Cn/Cf/Pn/Pf, same instances (main split, study 3's bug pool).

For each cell: family rate at 8 bits, at 4 bits (seed 11 only), difference with a 95% family-cluster bootstrap CI
and a two-sided sign-flip p (unadjusted). Also H1/H2 point estimates (code row - proof row; tokens per verified
repair) at each precision. Writes results/study3/precision.csv and precision.md.

Usage (PRL_PREREG=prereg3): python scripts/veribench/precision_arm.py --q4 runs/s3-main-4b --q8 runs/s3-main-4b-q8
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from prl.analysis import stats as S  # noqa: E402
from prl.analysis.report import _md_table, family_scores, load_runs  # noqa: E402
from prl.analysis.study2 import CODE_CELLS, PROOF_CELLS, _paired, cost_ratio_test, family_cost  # noqa: E402
from prl.config import PATHS, ensure_dir, study_config  # noqa: E402


def precision_tables(q4: pd.DataFrame, q8: pd.DataFrame, kinds: tuple[str, ...], an: dict, seed: int = 11):
    B, n_perm, rs = int(an["bootstrap"]), int(an["permutations"]), int(an["seed"])
    q4 = q4[(q4.split == "main") & (q4.seed == seed) & (q4.model == "qwen3.5-4b")]
    q8 = q8[(q8.split == "main") & (q8.seed == seed) & (q8.model == "qwen3.5-4b-q8")]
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
    for name, df, m in (("q8", q8, "qwen3.5-4b-q8"), (f"q4 (seed {seed})", q4, "qwen3.5-4b")):
        fams, x, y = _paired(df, CODE_CELLS, PROOF_CELLS, m, kinds)
        h2 = cost_ratio_test(family_cost(df, CODE_CELLS, m, kinds), family_cost(df, PROOF_CELLS, m, kinds), B=B, seed=rs)
        est.append({"precision": name, "families": len(fams), "rate_code": float(x.mean()), "rate_proof": float(y.mean()),
                    "diff_code_minus_proof": float((x - y).mean()), "tps_code": h2["tps_code"],
                    "tps_proof": h2["tps_proof"], "ratio": h2["ratio"]})
    return pd.DataFrame(rows), pd.DataFrame(est)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--q4", required=True)
    ap.add_argument("--q8", required=True)
    ap.add_argument("--kinds", default="mutant,natural")
    ap.add_argument("--seed", type=int, default=11)
    a = ap.parse_args()
    cells, pe = precision_tables(load_runs([Path(a.q4)]), load_runs([Path(a.q8)]), tuple(a.kinds.split(",")),
                                 study_config()["analysis"], a.seed)
    out = ensure_dir(PATHS.results / "study3")
    cells.to_csv(out / "precision.csv", index=False)
    pe.to_csv(out / "precision_estimates.csv", index=False)
    (out / "precision.md").write_text(
        f"# Study 3 precision arm (Qwen3.5-4B, Q8_0 vs Q4_K_M, seed {a.seed}, main split, kinds {a.kinds})\n\n"
        "Secondary, two-sided, unadjusted; 95% family-cluster bootstrap CI.\n\n" + _md_table(cells)
        + "\n## H1/H2 point estimates per precision\n\n" + _md_table(pe), encoding="utf-8")
    print((out / "precision.md").read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
