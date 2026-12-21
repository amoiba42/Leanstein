"""Study 6, confirmatory and secondary analysis (prereg6/analysis_plan.md). Frozen with the plan, before any run.

Usage (from the VeriBench study 6 code folder, PRL_PREREG=prereg6):
  python prereg6/analysis/analyze.py --vb 'runs/s6-*' --verina-root /abs/verina/code --verina 'runs/s6-*'
Reads each benchmark's predictions.json (written by calibrate.py before the freeze) and the study 6 runs; writes
results/study6/{confirmatory,cascade,secondary,cells}.csv and summary.md.
"""
from __future__ import annotations

import argparse
import glob
import json
from pathlib import Path

import numpy as np
import pandas as pd
from common import (ALPHA, B, CODE_CELLS, K_CELLS, MARGIN, N_PERM, PROOF_CELLS, ROOT, SEED, load_runs,
                    model_proved)

from prl.analysis import stats as S
from prl.analysis.study2 import _paired, cost_ratio_test, family_cost, row_scores
from prl.config import load_yaml

KINDS = ("natural",)
OUT = ROOT / "results" / "study6"


def md_table(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    fmt = [[f"{v:.4f}" if isinstance(v, float) else str(v) for v in r] for r in df.itertuples(index=False)]
    return "\n".join(["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)] + ["| " + " | ".join(r) + " |" for r in fmt])


def bench_runs(root: Path, spec: str) -> pd.DataFrame:
    ds = [Path(p) for p in sorted(glob.glob(spec if Path(spec).is_absolute() else str(root / spec)))
          if (Path(p) / "runs.jsonl").exists()]
    if not ds:
        return pd.DataFrame()
    df = load_runs(ds)
    return df[(df.split == "main") & df.kind.isin(KINDS)]


def diff_ci(x, y):
    d, lo90, hi90 = S.cluster_bootstrap_diff(x, y, B=B, seed=SEED, level=0.90)
    _, lo95, hi95 = S.cluster_bootstrap_diff(x, y, B=B, seed=SEED, level=0.95)
    return d, lo90, hi90, lo95, hi95


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--vb", default="runs/s6-*")
    ap.add_argument("--verina-root", required=True)
    ap.add_argument("--verina", default="runs/s6-*")
    a = ap.parse_args()
    benches = {"veribench": (ROOT, ROOT / "prereg6", a.vb), "verina": (Path(a.verina_root),
                                                                      Path(a.verina_root) / "prereg6v", a.verina)}
    conf, casc, sec, cells, sizes = [], [], [], [], []
    for bench, (root, pre, spec) in benches.items():
        cfg = load_yaml(pre / "study.yaml")
        primary = list(cfg["models"]["primary"]) + list(cfg["models"].get("conditional") or [])
        models = primary + list(cfg["models"].get("secondary") or [])
        pred = {r["model"]: r for r in json.loads((pre / "predictions.json").read_text(encoding="utf-8"))["arms"]}
        df = bench_runs(root, spec)
        nfam = int(df.family_id.nunique()) if len(df) else 0
        confirm = nfam >= int(cfg["bugs"]["min_natural_families"])
        sizes.append({"benchmark": bench, "families": nfam, "confirmatory": confirm, "runs": int(len(df))})
        for m in models:
            p = pred.get(m, {}).get("prediction", "none (secondary arm, no calibration)")
            row = {"benchmark": bench, "model": m, "primary": m in primary, "benchmark_confirmatory": confirm,
                   "prediction": p, "calibration_share": pred.get(m, {}).get("share")}
            if not len(df) or m not in set(df.model):
                conf.append({**row, "verdict": "no runs"})
                continue
            fams, x, y = _paired(df, CODE_CELLS, PROOF_CELLS, m, KINDS)
            d, lo90, hi90, lo95, hi95 = diff_ci(x, y)
            if p == "NI":
                _, pv = S.signflip_test(x + MARGIN, y, n_perm=N_PERM, seed=SEED, alternative="greater")
            elif p == "BEHIND":
                _, pv = S.signflip_test(x, y, n_perm=N_PERM, seed=SEED, alternative="less")
            else:
                pv = float("nan")
            c = cost_ratio_test(family_cost(df, CODE_CELLS, m, KINDS), family_cost(df, PROOF_CELLS, m, KINDS),
                                B=B, seed=SEED)
            k, n = model_proved(df, m, KINDS)
            conf.append({**row, "families": len(fams), "rate_code": float(x.mean()), "rate_proof": float(y.mean()),
                         "diff": d, "ci90_lo": lo90, "ci90_hi": hi90, "ci95_lo": lo95, "ci95_hi": hi95, "p": pv,
                         "study6_model_proved": k, "study6_proof_successes": n,
                         "study6_share": k / n if n else float("nan"), "token_ratio_code_proof": c["ratio"],
                         "ratio_ci95_lo": c["ratio_ci95_lo"], "ratio_ci95_hi": c["ratio_ci95_hi"]})
            # cascade K against the proof row (H6b) and secondary contrasts
            fk, xk, yk = _paired(df, K_CELLS, PROOF_CELLS, m, KINDS)
            if len(fk):
                from prl.analysis.study2 import noninferiority
                ni = noninferiority(xk, yk, MARGIN, B=B, n_perm=N_PERM, seed=SEED)
                ck = cost_ratio_test(family_cost(df, K_CELLS, m, KINDS), family_cost(df, PROOF_CELLS, m, KINDS),
                                     B=B, seed=SEED)
                casc.append({"benchmark": bench, "model": m, "primary": m in primary,
                             "benchmark_confirmatory": confirm, "families": len(fk), "rate_K": float(xk.mean()),
                             "rate_proof": float(yk.mean()), "diff": ni["diff"], "ci90_lo": ni["ci90_lo"],
                             "ci90_hi": ni["ci90_hi"], "p_noninf": ni["p_noninf"], "token_ratio_K_proof": ck["ratio"],
                             "ratio_ci95_lo": ck["ratio_ci95_lo"], "ratio_ci95_hi": ck["ratio_ci95_hi"],
                             "p_cost": ck["p_cost"]})
                for name, xs, ys in (("K - code row", K_CELLS, CODE_CELLS), ("K - Cf", K_CELLS, ("Cf",)),
                                     ("K - Pf", K_CELLS, ("Pf",)), ("Cf - Cn", ("Cf",), ("Cn",)),
                                     ("Pf - Pn", ("Pf",), ("Pn",))):
                    f2, u, v = _paired(df, xs, ys, m, KINDS)
                    dd, l2, h2 = S.cluster_bootstrap_diff(u, v, B=B, seed=SEED, level=0.95)
                    _, p2 = S.signflip_test(u, v, n_perm=N_PERM, seed=SEED, alternative="two-sided")
                    sec.append({"benchmark": bench, "model": m, "contrast": name, "families": len(f2), "diff": dd,
                                "ci95_lo": l2, "ci95_hi": h2, "p_two_sided": p2})
                kc = cost_ratio_test(family_cost(df, K_CELLS, m, KINDS), family_cost(df, CODE_CELLS, m, KINDS),
                                     B=B, seed=SEED)
                sec.append({"benchmark": bench, "model": m, "contrast": "token ratio K / code row",
                            "families": len(fk), "diff": kc["ratio"], "ci95_lo": kc["ratio_ci95_lo"],
                            "ci95_hi": kc["ratio_ci95_hi"], "p_two_sided": float("nan")})
            for cl in (*CODE_CELLS, *PROOF_CELLS, *K_CELLS):
                sub = df[(df.model == m) & (df.condition == cl)]
                if not len(sub):
                    continue
                sc = row_scores(df, (cl,), m, KINDS)
                cells.append({"benchmark": bench, "model": m, "condition": cl, "family_rate": float(sc.mean()),
                              "runs": int(len(sub)), "successes": int(sub.success.sum()),
                              "proved_by_model": int((sub[sub.success].proof_source == "model").sum()),
                              "tokens_total": int(sub.tokens_total.sum()) if "tokens_total" in sub else -1})
    cdf, kdf = pd.DataFrame(conf), pd.DataFrame(casc)
    for col in ("diff", "ci90_lo", "ci90_hi", "p"):
        if col not in cdf:
            cdf[col] = float("nan")
    # Holm family 1: the prediction tests of primary arms on confirmatory benchmarks
    t1 = cdf[cdf.primary & cdf.benchmark_confirmatory & cdf.prediction.isin(["NI", "BEHIND"]) & cdf.p.notna()]
    cdf["p_holm"] = float("nan")
    if len(t1):
        cdf.loc[t1.index, "p_holm"] = S.holm(list(t1.p))

    def verdict(r) -> str:
        if r.get("verdict") == "no runs" or pd.isna(r["diff"]):
            return "no runs"
        if r.prediction not in ("NI", "BEHIND"):
            return "no prediction"
        pval = r.p_holm if not pd.isna(r.p_holm) else r.p
        if pval < ALPHA:
            return "confirmed" if not pd.isna(r.p_holm) else "confirmed (exploratory)"
        if (r.prediction == "NI" and r.ci90_hi < -MARGIN) or (r.prediction == "BEHIND" and r.ci90_lo > 0):
            return "contradicted"
        return "not confirmed"
    cdf["verdict"] = cdf.apply(verdict, axis=1)
    made = cdf[cdf.primary & cdf.benchmark_confirmatory & cdf.prediction.isin(["NI", "BEHIND"])
               & (cdf.verdict != "no runs")]
    if made.empty:
        overall = "untested"
    elif (made.verdict == "contradicted").any():
        overall = "fails (a prediction is contradicted)"
    elif (made.verdict == "confirmed").all():
        overall = "passes (every prediction confirmed)"
    else:
        overall = "inconclusive"
    # Holm family 2: H6b (K non-inferior to the proof row) for primary arms on confirmatory benchmarks
    if len(kdf):
        t2 = kdf[kdf.primary & kdf.benchmark_confirmatory]
        kdf["p_noninf_holm"] = float("nan")
        if len(t2):
            kdf.loc[t2.index, "p_noninf_holm"] = S.holm(list(t2.p_noninf))
        kdf["H6b_noninferior"] = np.where(kdf.p_noninf_holm.notna(), kdf.p_noninf_holm < ALPHA, kdf.p_noninf < ALPHA)
    OUT.mkdir(parents=True, exist_ok=True)
    tabs = {"sizes": pd.DataFrame(sizes), "confirmatory": cdf, "cascade": kdf, "secondary": pd.DataFrame(sec),
            "cells": pd.DataFrame(cells)}
    for name, t in tabs.items():
        t.to_csv(OUT / f"{name}.csv", index=False, lineterminator="\n")
    md = ["# Study 6: natural bugs from new generators (prereg6/analysis_plan.md)", "",
          f"**Share rule (H6a): {overall}.**", ""]
    for name, t in tabs.items():
        md += [f"## {name}", "", md_table(t), ""]
    (OUT / "summary.md").write_text("\n".join(md), encoding="utf-8", newline="\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
