"""Study 3 paper macros: writes paper_issta/study3_results.tex from the study 3 output files (run after the pipeline,
on IREL, PRL_PREREG=prereg3). Every number comes from these files; nothing is typed in by hand.

Reads
  prereg3/power_note.json, prereg3/FREEZE.json          pilot power and the freeze digest
  results/study3_pilot/cells.csv                          pilot run count
  results/study3/{confirmatory,secondary,cells}.csv       main analysis (primary models)
  results/study3/precision.csv, precision_estimates.csv   precision arm (optional)
  results/study3_large/{confirmatory,secondary,cells}.csv larger-model arm (optional)
Defines \\sThreeProcedure, \\sThreeTables, \\sThreePrecision, \\sThreeStatus and \\sThreeResults.

Usage: python scripts/veribench/paper_tex.py [--root .] [--split main]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from study2_analysis import NICE, pct, pts, pval, tex  # noqa: E402

CELL_NAMES = {"Cn": "Cn", "Cf": "Cf", "Pn": "Pn", "Pf": "Pf"}


def _load(d: Path) -> dict | None:
    if not (d / "confirmatory.csv").exists():
        return None
    res = {k: pd.read_csv(d / f"{k}.csv") for k in ("confirmatory", "secondary", "cells")}
    res["margin"] = float(res["confirmatory"].margin.iloc[0])
    return res


def _join(xs: list[str]) -> str:
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def procedure(root: Path, main: dict, large: dict | None, prec: pd.DataFrame | None, *, prereg: str = "prereg3",
              pilot_dir: str = "study3_pilot") -> str:
    pw = json.loads((root / prereg / "power_note.json").read_text(encoding="utf-8"))
    fz = json.loads((root / prereg / "FREEZE.json").read_text(encoding="utf-8"))
    pilot = pd.read_csv(root / "results" / pilot_dir / "cells.csv")
    rows = [r for r in pw["rows"] if r["source"] == "pilot"]
    fam = sorted({int(r["source_families"]) for r in rows})
    obs = _join([f"{pts(r['observed_diff'])} points for {NICE.get(r['model'], r['model'])}" for r in rows])
    p_obs = _join([f"{r['power_h1_observed']:.3f} for {NICE.get(r['model'], r['model'])}" for r in rows])
    p_zero = _join([f"{r['power_h1_zero']:.3f}" for r in rows])
    p_h2 = _join(sorted({f"{r['power_h2_observed']:.3f}" for r in rows}))
    c = main["confirmatory"]
    prim = c[c.primary]
    main_runs = int(main["cells"][main["cells"].model.isin(prim.model)].runs.sum())
    s = (f"The pilot ran the {pilot.condition.nunique()} conditions on the pilot split ({_join(list(map(str, fam)))} scored families, "
         f"{int(pilot.runs.sum()):,} runs). The code-only row minus the code + proof row was {obs}. With "
         f"{int(pw['n_main'])} main families, the simulated power of H1 at that difference was {p_obs}; at a true "
         f"difference of zero it was {p_zero}, and the power of H2 at the observed costs was "
         f"{p_h2}. We froze the plan after the pilot and "
         f"before any main run (SHA-256 \\texttt{{{fz['digest'][:16]}}}, {fz['frozen_at'][:10]}). The main analysis "
         f"uses {main_runs:,} runs of the primary models on {_join(sorted({str(int(x)) for x in prim.families}))} "
         f"families.")
    for m in [m for m in main["cells"].model.unique() if m not in set(prim.model)]:
        mr = int(main["cells"][main["cells"].model == m].runs.sum())
        s += f" The secondary model {NICE.get(m, m)} adds {mr:,} runs."
    if prec is not None:
        s += f" The precision arm adds the four cells at 8 bits on {int(prec.families.min())} families."
    if large is not None:
        lr = int(large["cells"].runs.sum())
        s += f" The larger-model arm adds {lr:,} runs of Qwen3.5-35B-A3B."
    return s


def precision_tex(prec: pd.DataFrame, est: pd.DataFrame, seeds: str = "seed 11") -> tuple[str, str]:
    lines = [r"\begin{table}[t]", r"\centering\small",
             r"\caption{Study 3, precision arm: Qwen3.5-4B at 8 bits (Q8\_0) versus 4 bits (Q4\_K\_M), " + seeds + ", "
             r"same instances. Family verified-repair rate (\%); difference with 95\% family-cluster bootstrap CI; "
             r"two-sided $p$, unadjusted.}", r"\label{tab:s3prec}",
             r"\begin{tabular}{@{}lrrrrr@{}}", r"\toprule",
             r"Cell & Families & 4-bit & 8-bit & $\Delta$ [95\% CI] & $p$ \\", r"\midrule"]
    for _, r in prec.iterrows():
        lines.append(f"{CELL_NAMES.get(r.cell, r.cell)} & {int(r.families)} & {pct(r.rate_q4)} & {pct(r.rate_q8)} & "
                     f"{pts(r.diff_q8_minus_q4)} [{pts(r.ci95_lo)}, {pts(r.ci95_hi)}] & {pval(r.p_two_sided)} \\\\")
    lines += [r"\midrule", r"Precision & Families & Code & Proof & $\Delta$ (code $-$ proof) & Tok. ratio \\",
              r"\midrule"]
    for _, r in est.iterrows():
        name = "8-bit" if r.precision == "q8" else "4-bit"
        lines.append(f"{name} & {int(r.families)} & {pct(r.rate_code)} & {pct(r.rate_proof)} & "
                     f"{pts(r.diff_code_minus_proof)} & {r.ratio:.2f} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table}"]
    sig = int((prec.p_two_sided < 0.05).sum())
    lo, hi = float(prec.diff_q8_minus_q4.min()), float(prec.diff_q8_minus_q4.max())
    status = (f"At 8 bits the four cells moved by {pts(lo)} to {pts(hi)} points against 4 bits; "
              f"{'none' if sig == 0 else str(sig)} of the four differences had $p<0.05$ (unadjusted)")
    return "\n".join(lines), status


def build_study2(root: Path) -> str:
    """Study 2's procedure paragraph (its tables come from scripts/study2_analysis.py on IREL)."""
    main = _load(root / "results" / "study2")
    if main is None:
        raise SystemExit("results/study2/confirmatory.csv missing")
    text = procedure(root, main, None, None, prereg="prereg2", pilot_dir="study2_pilot")
    return ("% Generated by scripts/veribench/paper_tex.py --study 2 from prereg2/ and results/study2*/. Do not edit.\n"
            + r"\newcommand{\sTwoProcedure}{" + text + "}\n")


def build(root: Path, split: str) -> str:
    main = _load(root / "results" / "study3")
    if main is None:
        raise SystemExit("results/study3/confirmatory.csv missing: run the study 3 analysis first")
    # seeds 23 and 37 of the 35B and 8-bit arms were added after review (prereg3/deviations.md); use all three if present
    large = _load(root / "results" / "study3_large_3seeds") or _load(root / "results" / "study3_large")
    pdir = root / "results" / "study3_q8_3seeds" / "precision"
    seeds3 = (pdir / "precision.csv").exists()
    if not seeds3:
        pdir = root / "results" / "study3"
    pfile, efile = pdir / "precision.csv", pdir / "precision_estimates.csv"
    prec = pd.read_csv(pfile) if pfile.exists() else None
    est = pd.read_csv(efile) if efile.exists() else None
    both = main
    if large is not None:
        lc = large["confirmatory"].copy()
        lc["primary"] = False  # secondary arm: unadjusted p, never part of the Holm family
        both = {"confirmatory": pd.concat([main["confirmatory"], lc], ignore_index=True),
                "secondary": pd.concat([main["secondary"], large["secondary"]], ignore_index=True),
                "cells": main["cells"], "margin": main["margin"]}
    body = tex(both, split, study="Study 3", label="s3", macro="sThree",
               sec_note="Qwen3.5-35B-A3B secondary, unadjusted." if large is not None else "")
    # the 35B model's name makes the confirmatory table about 19 pt too wide at the default column spacing
    body = body.replace(r"\begin{tabular}{@{}lrrrrrrrr@{}}", r"\setlength{\tabcolsep}{3.5pt}\begin{tabular}{@{}lrrrrrrrr@{}}", 1)
    old = r"\newcommand{\sThreeResults}{\sThreeTables}"
    assert body.count(old) == 1
    out = [body.replace(old, "").rstrip("\n")]
    out.append(r"\newcommand{\sThreeProcedure}{" + procedure(root, main, large, prec) + "}")
    if prec is not None and est is not None:
        ptab, pstat = precision_tex(prec, est, "seeds 11, 23 and 37" if seeds3 else "seed 11")
        out.append(r"\newcommand{\sThreePrecision}{" + ptab + "}")
        out.append(r"\newcommand{\sThreePrecisionStatus}{" + pstat + "}")
        out.append(r"\newcommand{\sThreeResults}{\sThreeTables\sThreePrecision}")
    else:
        print("note: no precision arm files; \\sThreeResults has the main tables only", file=sys.stderr)
        out.append(r"\newcommand{\sThreeResults}{\sThreeTables}")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[2]))
    ap.add_argument("--split", default="main")
    ap.add_argument("--out", default="")
    ap.add_argument("--study", type=int, default=3, choices=(2, 3))
    a = ap.parse_args()
    root = Path(a.root)
    text = build_study2(root) if a.study == 2 else build(root, a.split)
    out = Path(a.out) if a.out else root / "paper_issta" / f"study{a.study}_" f"{'procedure' if a.study == 2 else 'results'}.tex"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
