"""Study 7 analysis (prereg7/analysis_plan.md). Frozen with the plan, before any study 7 run.

Usage (from the study 7 code folder, PRL_PREREG=prereg7):
  python prereg7/analysis/analyze.py --runs 'runs/s7-*' --study3 /abs/pig_vb/code/runs --study5 /abs/pig_s5/code/runs
Writes results/study7/{confirmatory,secondary,cells,onoff}.csv and summary.md.
"""
from __future__ import annotations

import argparse
import glob
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from prl.analysis import stats as S  # noqa: E402
from prl.analysis.report import load_runs  # noqa: E402
from prl.analysis.study2 import _paired, cost_ratio_test, family_cost, row_scores  # noqa: E402
from prl.config import load_yaml  # noqa: E402

CFG = load_yaml(ROOT / "prereg7" / "study.yaml")
A = CFG["analysis"]
B, N_PERM, SEED, ALPHA = int(A["bootstrap"]), int(A["permutations"]), int(A["seed"]), float(A["alpha"])
MARGIN = float(A["study2"]["margin"])
KINDS = ("mutant", "natural")
MODELS = list(CFG["models"]["primary"])
OFF = {"qwen3.5-4b-think": "qwen3.5-4b", "qwen3.5-9b-think": "qwen3.5-9b"}
S3 = {"qwen3.5-4b": ["s3-main-4b"], "qwen3.5-9b": ["s3-main-9b-a", "s3-main-9b-b"]}
S5 = {"qwen3.5-4b": ["s5-4b-s11"], "qwen3.5-9b": ["s5-9b-s11"]}
OUT = ROOT / "results" / "study7"


def md_table(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    fmt = [[f"{v:.4f}" if isinstance(v, float) else str(v) for v in r] for r in df.itertuples(index=False)]
    return "\n".join(["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)] + ["| " + " | ".join(r) + " |" for r in fmt])


def two_sided(df, xs, ys, m):
    f, x, y = _paired(df, xs, ys, m, KINDS)
    d, lo, hi = S.cluster_bootstrap_diff(x, y, B=B, seed=SEED, level=0.95)
    _, p = S.signflip_test(x, y, n_perm=N_PERM, seed=SEED, alternative="two-sided")
    return {"families": len(f), "diff": d, "ci95_lo": lo, "ci95_hi": hi, "p_two_sided": p}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="runs/s7-*")
    ap.add_argument("--study3", required=True)
    ap.add_argument("--study5", required=True)
    a = ap.parse_args()
    fams = set((ROOT / "prereg7" / "subset.txt").read_text(encoding="utf-8").split())
    ds = [Path(p) for p in sorted(glob.glob(str(ROOT / a.runs))) if (Path(p) / "runs.jsonl").exists()]
    df = load_runs(ds)
    df = df[(df.split == "main") & df.family_id.isin(fams) & df.kind.isin(KINDS)]
    att = pd.concat([pd.read_json(d / "attempts.jsonl", lines=True) for d in ds if (d / "attempts.jsonl").exists()],
                    ignore_index=True)
    conf, sec, cells, onoff = [], [], [], []
    for m in MODELS:
        if m not in set(df.model):
            continue
        f, x, y = _paired(df, ("K",), ("Pf",), m, KINDS)
        d, lo, hi = S.cluster_bootstrap_diff(x, y, B=B, seed=SEED, level=0.90)
        _, p = S.signflip_test(x + MARGIN, y, n_perm=N_PERM, seed=SEED, alternative="greater")
        c = cost_ratio_test(family_cost(df, ("K",), m, KINDS), family_cost(df, ("Pf",), m, KINDS), B=B, seed=SEED)
        conf.append({"model": m, "families": len(f), "rate_K": float(x.mean()), "rate_Pf": float(y.mean()),
                     "diff": d, "ci90_lo": lo, "ci90_hi": hi, "p_noninf": p, "token_ratio_K_Pf": c["ratio"],
                     "ratio_ci95_lo": c["ratio_ci95_lo"], "ratio_ci95_hi": c["ratio_ci95_hi"]})
        for name, xs, ys in (("Cf - Pf", ("Cf",), ("Pf",)), ("K - Cf", ("K",), ("Cf",))):
            sec.append({"model": m, "contrast": name, **two_sided(df, xs, ys, m)})
        cc = cost_ratio_test(family_cost(df, ("Cf",), m, KINDS), family_cost(df, ("Pf",), m, KINDS), B=B, seed=SEED)
        sec.append({"model": m, "contrast": "token ratio Cf / Pf", "families": len(f), "diff": cc["ratio"],
                    "ci95_lo": cc["ratio_ci95_lo"], "ci95_hi": cc["ratio_ci95_hi"], "p_two_sided": float("nan")})
        for cl in ("Cf", "Pf", "K"):
            sub = df[(df.model == m) & (df.condition == cl)]
            at = att[(att.model == m) & (att.condition == cl)] if len(att) else att
            cut = int((at.finish_reason == "length").sum()) if "finish_reason" in at else -1
            cells.append({"model": m, "condition": cl, "family_rate": float(row_scores(df, (cl,), m, KINDS).mean()),
                          "runs": int(len(sub)), "successes": int(sub.success.sum()),
                          "proved_by_model": int((sub[sub.success].proof_source == "model").sum()),
                          "generations": int(len(at)), "generations_cut": cut,
                          "tokens_per_run": float(sub.total_tokens.mean())})
        # reasoning on vs off, same families, instances and seed (descriptive)
        mo = OFF[m]
        off = pd.concat([load_runs([Path(a.study3) / d for d in S3[mo]]), load_runs([Path(a.study5) / d for d in S5[mo]])],
                        ignore_index=True)
        off = off[(off.split == "main") & (off.model == mo) & (off.seed == 11) & off.family_id.isin(fams)
                  & off.kind.isin(KINDS) & off.condition.isin(["Cf", "Pf", "K"])]
        off = off.assign(model=m + " (reasoning off)")
        both = pd.concat([df[df.model == m].assign(model=m + " (reasoning on)"), off], ignore_index=True)
        for cl in ("Cf", "Pf", "K"):
            on_s = row_scores(both, (cl,), m + " (reasoning on)", KINDS)
            off_s = row_scores(both, (cl,), m + " (reasoning off)", KINDS)
            com = sorted(set(on_s.index) & set(off_s.index))
            u, v = on_s.loc[com].to_numpy(float), off_s.loc[com].to_numpy(float)
            dd, l2, h2 = S.cluster_bootstrap_diff(u, v, B=B, seed=SEED, level=0.95)
            onoff.append({"model": m, "condition": cl, "families": len(com), "rate_on": float(u.mean()),
                          "rate_off": float(v.mean()), "diff_on_minus_off": dd, "ci95_lo": l2, "ci95_hi": h2})
    cf = pd.DataFrame(conf)
    if len(cf):
        cf["p_noninf_holm"] = S.holm(list(cf.p_noninf))
        cf["H7a_noninferior"] = cf.p_noninf_holm < ALPHA
    OUT.mkdir(parents=True, exist_ok=True)
    tabs = {"confirmatory": cf, "secondary": pd.DataFrame(sec), "cells": pd.DataFrame(cells),
            "onoff": pd.DataFrame(onoff)}
    md = ["# Study 7: reasoning on (prereg7/analysis_plan.md)", ""]
    for name, t in tabs.items():
        t.to_csv(OUT / f"{name}.csv", index=False, lineterminator="\n")
        md += [f"## {name}", "", md_table(t), ""]
    (OUT / "summary.md").write_text("\n".join(md), encoding="utf-8", newline="\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
