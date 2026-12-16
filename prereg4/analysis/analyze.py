"""Study 4, confirmatory and secondary analysis of the main runs (prereg4/analysis_plan.md). Frozen.

Usage (from the study 4 code folder): python prereg4/analysis/analyze.py --main 'runs/s4-main-*'
Reads results/study4/predictions.json; writes results/study4/{confirmatory,secondary,cells}.csv and summary.md.
"""
from __future__ import annotations

import argparse
import json

import pandas as pd
from common import CODE_CELLS, KINDS, MARGIN, MODELS, OUT, PROOF_CELLS, A, load_runs, model_proved, study_dirs

from prl.analysis import stats as S
from prl.analysis.study2 import _paired, cost_ratio_test, family_cost, row_scores

B, N_PERM, SEED, ALPHA = int(A["bootstrap"]), int(A["permutations"]), int(A["seed"]), float(A["alpha"])


def md_table(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    fmt = [[f"{v:.3f}" if isinstance(v, float) else str(v) for v in r] for r in df.itertuples(index=False)]
    return "\n".join(["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)] + ["| " + " | ".join(r) + " |" for r in fmt])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--main", default="runs/s4-main-*")
    a = ap.parse_args()
    pred = {r["model"]: r for r in json.loads((OUT / "predictions.json").read_text(encoding="utf-8"))["arms"]}
    df = load_runs(study_dirs(a.main))
    df = df[df.split == "main"]
    conf, sec, cells = [], [], []
    for m in MODELS:
        if m not in set(df.model):
            conf.append({"model": m, "prediction": pred[m]["prediction"]})
            continue
        fams, x, y = _paired(df, CODE_CELLS, PROOF_CELLS, m, KINDS)
        d, lo90, hi90 = S.cluster_bootstrap_diff(x, y, B=B, seed=SEED, level=0.90)
        _, lo95, hi95 = S.cluster_bootstrap_diff(x, y, B=B, seed=SEED, level=0.95)
        p = pred[m]["prediction"]
        if p == "NI":
            _, pv = S.signflip_test(x + MARGIN, y, n_perm=N_PERM, seed=SEED, alternative="greater")
        elif p == "BEHIND":
            _, pv = S.signflip_test(x, y, n_perm=N_PERM, seed=SEED, alternative="less")
        else:
            pv = float("nan")
        c = cost_ratio_test(family_cost(df, CODE_CELLS, m, KINDS), family_cost(df, PROOF_CELLS, m, KINDS), B=B, seed=SEED)
        k, n = model_proved(df, m)
        conf.append({"model": m, "families": len(fams), "prediction": p, "pilot_share": pred[m]["share"],
                     "rate_code": float(x.mean()), "rate_proof": float(y.mean()), "diff": d,
                     "ci90_lo": lo90, "ci90_hi": hi90, "ci95_lo": lo95, "ci95_hi": hi95, "p": pv,
                     "main_model_proved": k, "main_proof_successes": n, "main_share": k / n if n else float("nan"),
                     "token_ratio": c["ratio"], "ratio_ci95_lo": c["ratio_ci95_lo"], "ratio_ci95_hi": c["ratio_ci95_hi"]})
        for name, xs, ys in (("prompt, code only: Cf - Cn", ("Cf",), ("Cn",)),
                             ("prompt, code + proof: Pf - Pn", ("Pf",), ("Pn",))):
            f2, u, v = _paired(df, xs, ys, m, KINDS)
            dd, l2, h2 = S.cluster_bootstrap_diff(u, v, B=B, seed=SEED, level=0.95)
            _, p2 = S.signflip_test(u, v, n_perm=N_PERM, seed=SEED, alternative="two-sided")
            sec.append({"model": m, "comparison": name, "families": len(f2), "diff": dd, "ci95_lo": l2,
                        "ci95_hi": h2, "p_two_sided": p2})
        sc = {cl: row_scores(df, (cl,), m, KINDS) for cl in (*CODE_CELLS, *PROOF_CELLS)}
        common = sorted(set.intersection(*[set(s.index) for s in sc.values()]))
        inter = ((sc["Cf"] - sc["Cn"]) - (sc["Pf"] - sc["Pn"])).loc[common].to_numpy(float)
        zero = inter * 0
        di, li, hi_ = S.cluster_bootstrap_diff(inter, zero, B=B, seed=SEED, level=0.95)
        _, pi = S.signflip_test(inter, zero, n_perm=N_PERM, seed=SEED, alternative="two-sided")
        sec.append({"model": m, "comparison": "interaction: (Cf-Cn) - (Pf-Pn)", "families": len(common), "diff": di,
                    "ci95_lo": li, "ci95_hi": hi_, "p_two_sided": pi})
        for cl in (*CODE_CELLS, *PROOF_CELLS):
            sub = df[(df.model == m) & (df.condition == cl) & df.kind.isin(KINDS)]
            cells.append({"model": m, "condition": cl, "family_rate": float(sc[cl].mean()), "runs": int(len(sub)),
                          "successes": int(sub.success.sum()),
                          "proved_by_model": int((sub[sub.success].proof_source == "model").sum())})
    cdf = pd.DataFrame(conf)
    for col in ("diff", "ci90_lo", "ci90_hi", "p"):
        if col not in cdf:
            cdf[col] = float("nan")
    tested = cdf[cdf.prediction.isin(["NI", "BEHIND"]) & cdf.p.notna()]
    cdf["p_holm"] = float("nan")
    if len(tested):
        cdf.loc[tested.index, "p_holm"] = S.holm(list(tested.p))

    def verdict(r) -> str:
        if pd.isna(r["diff"]):
            return "no main runs"
        if r.prediction not in ("NI", "BEHIND"):
            return "no prediction"
        if r.p_holm < ALPHA:
            return "confirmed"
        if (r.prediction == "NI" and r.ci90_hi < -MARGIN) or (r.prediction == "BEHIND" and r.ci90_lo > 0):
            return "contradicted"
        return "not confirmed"
    cdf["verdict"] = cdf.apply(verdict, axis=1)
    made = cdf[cdf.prediction.isin(["NI", "BEHIND"])]
    if made.empty:
        overall = "untested (no arm received a prediction)"
    elif (made.verdict == "contradicted").any():
        overall = "fails (a prediction is contradicted)"
    elif (made.verdict == "confirmed").all():
        overall = "passes (every prediction confirmed)"
    else:
        overall = "inconclusive"
    OUT.mkdir(parents=True, exist_ok=True)
    cdf.to_csv(OUT / "confirmatory.csv", index=False, lineterminator="\n")
    pd.DataFrame(sec).to_csv(OUT / "secondary.csv", index=False, lineterminator="\n")
    pd.DataFrame(cells).to_csv(OUT / "cells.csv", index=False, lineterminator="\n")
    md = ["# Study 4: prospective test of the model-proved-share rule\n", f"**Rule: {overall}.**\n",
          "## Confirmatory\n", md_table(cdf), "\n## Secondary\n", md_table(pd.DataFrame(sec)),
          "\n## Cells\n", md_table(pd.DataFrame(cells))]
    (OUT / "summary.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
