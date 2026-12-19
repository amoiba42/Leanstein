"""Post-hoc sensitivity analyses of the studies 2 and 3 code-only vs code + proof comparison (prereg3/deviations.md,
2026-12-14). Exploratory: nothing here changes a confirmatory result. Reads only run logs; no model, no Lean.

For every arm (benchmark x model x precision) it reports:
  margins.csv  H1 at margins of 2.5, 5 and 10 points: one-sided sign-flip p (Holm over the study's primary tests,
               as in the confirmatory analysis, for primary models), 90% CI, verdict.
  pools.csv    code - proof and the token ratio per verified repair on natural bugs only and on mutants only
               (and, for Qwen3.5-9B, without the natural bugs that Qwen3.5-9B itself generated).
  sets.csv     VeriBench only: the 90% CI of code - proof from a two-level bootstrap that resamples VeriBench sets
               and then families within each drawn set, next to the family-level CI. The two-level bootstrap
               counts the within-set variance twice, so it is conservative; leave-one-set-out is reported next to it.
  loso.csv     VeriBench only: code - proof with each set left out in turn (sets.csv gives the range).
  seed11.csv   every arm at seed 11 only, the one seed all arms share: code - proof with 90% CI, and the share of
               the code + proof row's successful runs whose proof the model wrote.
  tokens.csv   code / proof token ratios per verified repair, per run and per model call (attempt), with 95%
               family-bootstrap CIs.
Writes results/sensitivity/*.csv, summary.md and paper_issta/sensitivity.tex.

Usage: python scripts/sensitivity.py [--root .] [--arms s2,s3,q8,35b,9b]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from prl.analysis import stats as S  # noqa: E402
from prl.analysis.report import _md_table, load_runs  # noqa: E402
from prl.analysis.study2 import CODE_CELLS, PROOF_CELLS, _paired, cost_ratio_test, family_cost  # noqa: E402
from prl.config import load_yaml  # noqa: E402

KINDS = ("mutant", "natural")
MARGINS = (0.025, 0.05, 0.10)
# key: (benchmark, prereg, run folders, models, seeds used by the paper's table, primary models of that study)
ARMS = {
    "s2": ("VERINA", "prereg2", ["s2-main-2b", "s2-main-4b", "s2-main-gemma"],
           ["qwen3.5-2b", "qwen3.5-4b", "gemma-4-e4b-it"], None, ["qwen3.5-2b", "qwen3.5-4b"]),
    "s3": ("VeriBench", "prereg3", ["s3-main-2b", "s3-main-4b"], ["qwen3.5-2b", "qwen3.5-4b"], None,
           ["qwen3.5-2b", "qwen3.5-4b"]),
    # seeds 23 and 37 of these two arms were added after review (prereg3/deviations.md, 2026-12-18)
    "q8": ("VeriBench", "prereg3", ["s3-main-4b-q8", "s3-main-4b-q8-s23", "s3-main-4b-q8-s37"], ["qwen3.5-4b-q8"],
           None, []),
    "35b": ("VeriBench", "prereg3", ["s3-main-35b", "s3-main-35b-s23", "s3-main-35b-s37"], ["qwen3.5-35b-a3b"],
            None, []),
    "9b": ("VeriBench", "prereg3", ["s3-main-9b-a", "s3-main-9b-b"], ["qwen3.5-9b"], None, []),
}
NICE = {"qwen3.5-2b": "Qwen3.5-2B", "qwen3.5-4b": "Qwen3.5-4B", "gemma-4-e4b-it": "Gemma-4-E4B",
        "qwen3.5-4b-q8": "Qwen3.5-4B (8-bit)", "qwen3.5-35b-a3b": "Qwen3.5-35B-A3B", "qwen3.5-9b": "Qwen3.5-9B"}
OWN_NATURAL = {"qwen3.5-9b": "__nat__qwen3.5-9b__"}   # instance-id marker of bugs a repair model generated itself


def vb_set(family_id: str) -> str:
    return family_id.split("__")[1]


def set_bootstrap(fams: list[str], d: np.ndarray, *, B: int, seed: int, level: float = 0.90) -> tuple[float, float]:
    """Two-level bootstrap of the mean family difference: draw sets with replacement, then families within each
    drawn set with replacement; the statistic is the mean over all drawn families."""
    sets = pd.Series([vb_set(f) for f in fams])
    groups = [np.flatnonzero(sets.to_numpy() == s) for s in sorted(sets.unique())]
    rng = np.random.default_rng(seed)
    means = np.empty(B)
    for b in range(B):
        tot, cnt = 0.0, 0
        for gi in rng.integers(0, len(groups), size=len(groups)):
            g = groups[gi]
            pick = g[rng.integers(0, len(g), size=len(g))]
            tot += d[pick].sum()
            cnt += len(pick)
        means[b] = tot / cnt
    lo, hi = np.quantile(means, [(1 - level) / 2, 1 - (1 - level) / 2])
    return float(lo), float(hi)


def ratio_ci(fc: pd.DataFrame, fp: pd.DataFrame, num: str, den: str, *, B: int, seed: int) -> tuple[float, float, float]:
    """(sum num / sum den) of the code row over the same quantity of the proof row; 95% family-bootstrap CI."""
    fams = sorted(set(fc.index) & set(fp.index))
    a = fc.loc[fams, [num, den]].to_numpy(float)
    b = fp.loc[fams, [num, den]].to_numpy(float)

    def q(m):
        return m[..., 0].sum(-1) / np.maximum(m[..., 1].sum(-1), 1e-9)

    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(fams), size=(B, len(fams)))
    with np.errstate(divide="ignore", invalid="ignore"):
        r = q(a[idx]) / q(b[idx])
    r = r[np.isfinite(r)]
    lo, hi = np.quantile(r, [0.025, 0.975])
    return float(q(a) / q(b)), float(lo), float(hi)


def fam_agg(df: pd.DataFrame, cells, model, kinds) -> pd.DataFrame:
    sub = df[df.condition.isin(cells) & (df.model == model) & df.kind.isin(kinds)]
    return sub.groupby("family_id").agg(tokens=("total_tokens", "sum"), succ=("success", "sum"),
                                        runs=("success", "size"), calls=("n_attempts", "sum"))


def analyse(root: Path, arms: list[str]) -> dict[str, pd.DataFrame]:
    out = {k: [] for k in ("margins", "pools", "sets", "loso", "seed11", "tokens")}
    for key in arms:
        bench, prereg, dirs, models, _, primary = ARMS[key]
        paths = [root / "runs" / d for d in dirs]
        if not all((p / "runs.jsonl").exists() for p in paths):
            print(f"skip {key}: run logs missing")
            continue
        a = load_yaml(root / prereg / "study.yaml")["analysis"]
        B, n_perm, seed, alpha = int(a["bootstrap"]), int(a["permutations"]), int(a["seed"]), float(a["alpha"])
        df = load_runs(paths)
        df = df[df.split == "main"]
        # margins, with Holm over the study's primary tests as in the confirmatory analysis
        rows = []
        for m in models:
            fams, x, y = _paired(df, CODE_CELLS, PROOF_CELLS, m, KINDS)
            d, lo90, hi90 = S.cluster_bootstrap_diff(x, y, B=B, seed=seed, level=0.90)
            p_cost = cost_ratio_test(family_cost(df, CODE_CELLS, m, KINDS), family_cost(df, PROOF_CELLS, m, KINDS),
                                     B=B, seed=seed)["p_cost"]
            for mg in MARGINS:
                _, p = S.signflip_test(x + mg, y, n_perm=n_perm, seed=seed, alternative="greater")
                rows.append({"benchmark": bench, "model": m, "primary": m in primary, "families": len(fams),
                             "diff": d, "ci90_lo": lo90, "ci90_hi": hi90, "margin": mg, "p_noninf": p,
                             "p_cost": p_cost})
        r = pd.DataFrame(rows)
        for mg in MARGINS:
            prim = r[(r.margin == mg) & r.primary]
            if len(prim):
                adj = S.holm(list(prim.p_noninf) + list(prim.p_cost))
                r.loc[prim.index, "p_noninf_holm"] = adj[:len(prim)]
        r["p_used"] = r["p_noninf_holm"].where(r.primary, r["p_noninf"]) if "p_noninf_holm" in r else r["p_noninf"]
        r["noninferior"] = r.p_used < alpha
        out["margins"].append(r)
        for m in models:
            pools = [("natural only", ("natural",), None), ("mutants only", ("mutant",), None)]
            if m in OWN_NATURAL:
                pools.append(("without own natural bugs", KINDS, OWN_NATURAL[m]))
            for name, kinds, drop in pools:
                sub = df if drop is None else df[~df.instance_id.str.contains(drop, regex=False)]
                fams, x, y = _paired(sub, CODE_CELLS, PROOF_CELLS, m, kinds)
                if not fams:
                    continue
                d, lo, hi = S.cluster_bootstrap_diff(x, y, B=B, seed=seed, level=0.90)
                c = cost_ratio_test(family_cost(sub, CODE_CELLS, m, kinds), family_cost(sub, PROOF_CELLS, m, kinds),
                                    B=B, seed=seed)
                out["pools"].append({"benchmark": bench, "model": m, "pool": name, "families": len(fams),
                                     "rate_code": float(x.mean()), "rate_proof": float(y.mean()), "diff": d,
                                     "ci90_lo": lo, "ci90_hi": hi, "token_ratio": c["ratio"],
                                     "ratio_ci95_lo": c["ratio_ci95_lo"], "ratio_ci95_hi": c["ratio_ci95_hi"]})
            if bench == "VeriBench":
                fams, x, y = _paired(df, CODE_CELLS, PROOF_CELLS, m, KINDS)
                _, flo, fhi = S.cluster_bootstrap_diff(x, y, B=B, seed=seed, level=0.90)
                slo, shi = set_bootstrap(fams, x - y, B=B, seed=seed)
                sets = np.array([vb_set(f) for f in fams])
                loso = []
                for st in sorted(set(sets)):
                    keep = sets != st
                    loso.append({"model": m, "left_out": st, "families": int(keep.sum()),
                                 "diff": float((x[keep] - y[keep]).mean())})
                out["loso"] += loso
                ld = pd.DataFrame(loso).set_index("left_out")["diff"]
                out["sets"].append({"model": m, "families": len(fams), "sets": len(set(sets)),
                                    "diff": float((x - y).mean()), "family_ci90_lo": flo, "family_ci90_hi": fhi,
                                    "set_ci90_lo": slo, "set_ci90_hi": shi,
                                    "loso_min": float(ld.min()), "loso_min_set": ld.idxmin(),
                                    "loso_max": float(ld.max()), "loso_max_set": ld.idxmax()})
            s11 = df[df.seed == 11]
            fams, x, y = _paired(s11, CODE_CELLS, PROOF_CELLS, m, KINDS)
            d, lo, hi = S.cluster_bootstrap_diff(x, y, B=B, seed=seed, level=0.90)
            pb = s11[s11.condition.isin(PROOF_CELLS) & (s11.model == m) & s11.kind.isin(KINDS) & s11.success]
            k = int((pb.proof_source == "model").sum())
            out["seed11"].append({"benchmark": bench, "model": m, "seeds_in_arm": int(df[df.model == m].seed.nunique()),
                                  "families": len(fams), "diff": d, "ci90_lo": lo, "ci90_hi": hi,
                                  "model_proved": k, "proof_successes": len(pb),
                                  "share": k / len(pb) if len(pb) else float("nan")})
            fc, fp = fam_agg(df, CODE_CELLS, m, KINDS), fam_agg(df, PROOF_CELLS, m, KINDS)
            row = {"benchmark": bench, "model": m}
            for name, num, den in (("per_repair", "tokens", "succ"), ("per_run", "tokens", "runs"),
                                   ("per_call", "tokens", "calls")):
                v, lo, hi = ratio_ci(fc, fp, num, den, B=B, seed=seed)
                row |= {name: v, f"{name}_lo": lo, f"{name}_hi": hi}
            row |= {"calls_per_run_code": float(fc.calls.sum() / fc.runs.sum()),
                    "calls_per_run_proof": float(fp.calls.sum() / fp.runs.sum())}
            out["tokens"].append(row)
    return {k: (pd.concat(v, ignore_index=True) if k == "margins" and v else pd.DataFrame(v))
            for k, v in out.items()}


def pt(v: float, signed: bool = True) -> str:
    v = round(v * 100, 1) + 0.0   # no "-0.0" for values like -5e-18
    s = f"{v:+.1f}" if signed else f"{v:.1f}"
    return s.replace("-", "$-$")


def tex(res: dict[str, pd.DataFrame]) -> str:
    """Two tables: the margin and pool sensitivity per arm, and the token ratios."""
    mg, po, se, tk = res["margins"], res["pools"], res["sets"], res["tokens"]
    L = [r"% generated by scripts/sensitivity.py from the run logs; do not edit",
         r"\newcommand{\sensMain}{",
         r"\begin{table}[t]", r"\centering", r"\footnotesize", r"\setlength{\tabcolsep}{1.8pt}",
         r"\caption{Sensitivity of code only $-$ code + proof (points; exploratory, post hoc). Margins: verdict of "
         r"the non-inferiority test at each margin (Holm-adjusted within the study for the primary models, as in "
         r"the confirmatory test; unadjusted otherwise); \checkmark{} = non-inferior. Natural / mutants: the "
         r"difference on each bug kind alone, with 90\% CI (VERINA 33 / 105 families, VeriBench 53 / 216); estimates, "
         r"not tests. Sets: 90\% CI when VeriBench's 29 sets, then families within them, are resampled "
         r"(conservative). LOSO: range of $\Delta$ when each of the 29 sets in turn is left out.}",
         r"\label{tab:sens}",
         r"\begin{tabular}{@{}llrcccrrrr@{}}", r"\toprule",
         r"Bench. & Model & $\Delta$ & 2.5 & 5 & 10 & Natural & Mutants & Sets & LOSO \\", r"\midrule"]
    for (bench, m), g in mg.groupby(["benchmark", "model"], sort=False):
        marks = " & ".join(r"\checkmark" if g[g.margin == x].noninferior.iloc[0] else "--" for x in MARGINS)
        d = g["diff"].iloc[0]

        def pool(name, bench=bench, m=m):
            r = po[(po.benchmark == bench) & (po.model == m) & (po.pool == name)]
            if r.empty:
                return "--"
            r = r.iloc[0]
            return f"{pt(r['diff'])} [{pt(r.ci90_lo)}, {pt(r.ci90_hi)}]"
        s = se[se.model == m] if bench == "VeriBench" and not se.empty else pd.DataFrame()
        sets = f"[{pt(s.set_ci90_lo.iloc[0])}, {pt(s.set_ci90_hi.iloc[0])}]" if len(s) else "--"
        loso = f"{pt(s.loso_min.iloc[0])} to {pt(s.loso_max.iloc[0])}" if len(s) else "--"
        L.append(f"{bench} & {NICE.get(m, m)} & {pt(d)} & {marks} & {pool('natural only')} & "
                 f"{pool('mutants only')} & {sets} & {loso} \\\\")
    L += [r"\bottomrule", r"\end{tabular}", r"\end{table}", "}", r"\newcommand{\sensTokens}{",
          r"\begin{table}[t]", r"\centering", r"\small",
          r"\caption{Tokens of the code-only row relative to the code + proof row (ratio; 95\% family-bootstrap "
          r"CI), per verified repair, per run and per model call, and model calls per run (code-only row, code + proof "
          r"row).}",
          r"\label{tab:tokens}", r"\setlength{\tabcolsep}{3.5pt}",
          r"\begin{tabular}{@{}llrrrr@{}}", r"\toprule",
          r"Bench. & Model & Per repair & Per run & Per call & Calls/run \\", r"\midrule"]
    for _, r in tk.iterrows():
        cell = [f"{r[k]:.2f} [{r[k + '_lo']:.2f}, {r[k + '_hi']:.2f}]" for k in ("per_repair", "per_run", "per_call")]
        L.append(f"{r.benchmark} & {NICE.get(r.model, r.model)} & " + " & ".join(cell)
                 + f" & {r.calls_per_run_code:.1f}, {r.calls_per_run_proof:.1f} \\\\")
    L += [r"\bottomrule", r"\end{tabular}", r"\end{table}", "}", r"\newcommand{\sensSeedEleven}{",
          r"\begin{table}[t]", r"\centering", r"\small",
          r"\caption{Every arm of studies 2 and 3 at seed 11, the one seed all of them ran: code only $-$ code + proof (points, 90\% CI) "
          r"and the share of the code + proof row's successful runs whose proof the model wrote. LOSO: range of "
          r"$\Delta$ over all seeds when each of VeriBench's 29 sets in turn is left out.}",
          r"\label{tab:seed11}", r"\begin{tabular}{@{}llrrrr@{}}", r"\toprule",
          r"Bench. & Model & Seeds & $\Delta$ at seed 11 & Model-proved at seed 11 & LOSO \\", r"\midrule"]
    def loso_range(m):
        s = se[se.model == m]
        return f"{pt(s.loso_min.iloc[0])} to {pt(s.loso_max.iloc[0])}" if len(s) else "--"
    for _, r in res["seed11"].sort_values(["share", "diff"], ascending=[True, False]).iterrows():
        L.append(f"{r.benchmark} & {NICE.get(r.model, r.model)} & {r.seeds_in_arm} & {pt(r['diff'])} "
                 f"[{pt(r.ci90_lo)}, {pt(r.ci90_hi)}] & {r.model_proved}/{r.proof_successes} "
                 f"({100 * r.share:.1f}\\%) & {loso_range(r.model) if r.benchmark == 'VeriBench' else '--'} \\\\")
    L += [r"\bottomrule", r"\end{tabular}", r"\end{table}", "}",
          r"\newcommand{\sensTables}{\sensMain\sensTokens\sensSeedEleven}"]
    return "\n".join(L) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--arms", default=",".join(ARMS))
    ap.add_argument("--no-tex", action="store_true")
    a = ap.parse_args()
    root = Path(a.root).resolve()
    res = analyse(root, a.arms.split(","))
    out = root / "results" / "sensitivity"
    out.mkdir(parents=True, exist_ok=True)
    md = ["# Sensitivity analyses (post hoc, exploratory; scripts/sensitivity.py)\n"]
    for k, v in res.items():
        v.to_csv(out / f"{k}.csv", index=False, lineterminator="\n")
        md += [f"## {k}\n", _md_table(v) if not v.empty else "(none)\n"]
    (out / "summary.md").write_text("\n".join(md), encoding="utf-8", newline="\n")
    if not a.no_tex:
        tex_out = root / "paper_issta" / "sensitivity.tex"
        tex_out.parent.mkdir(parents=True, exist_ok=True)
        tex_out.write_text(tex(res), encoding="utf-8", newline="\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
