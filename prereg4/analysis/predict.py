"""Study 4, step 2: the prediction for each arm from its pilot (prereg4/analysis_plan.md). Mechanical; frozen.

Usage (from the study 4 code folder): python prereg4/analysis/predict.py --pilot 'runs/s4-pilot-*'
Writes results/study4/predictions.json and predictions.md.
"""
from __future__ import annotations

import argparse
import hashlib
import json

from common import KINDS, MODELS, OUT, PROOF_CELLS, RULE, load_runs, model_proved, study_dirs


def predict(k: int, n: int) -> str:
    if n < int(RULE["min_pilot_successes"]):
        return "none (too few pilot successes)"
    s = k / n
    if s < float(RULE["share_low"]):
        return "NI"
    if s >= float(RULE["share_high"]):
        return "BEHIND"
    return "none (share between thresholds)"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", default="runs/s4-pilot-*")
    a = ap.parse_args()
    dirs = study_dirs(a.pilot)
    df = load_runs(dirs)
    df = df[df.split == "pilot"]
    rows = []
    for m in MODELS:
        sub = df[(df.model == m) & df.kind.isin(KINDS)]
        k, n = model_proved(df, m)
        cells = {c: {"runs": int((sub.condition == c).sum()), "successes": int(sub[sub.condition == c].success.sum())}
                 for c in ("Cn", "Cf", *PROOF_CELLS)}
        rows.append({"model": m, "pilot_runs": int(len(sub)), "proof_cell_successes": n, "model_proved": k,
                     "share": (k / n) if n else None, "prediction": predict(k, n), "cells": cells})
    rec = {"rule": {k: RULE[k] for k in ("share_low", "share_high", "min_pilot_successes")},
           "pilot_dirs": [d.name for d in dirs],
           "pilot_runs_sha256": {d.name: hashlib.sha256((d / "runs.jsonl").read_bytes()).hexdigest() for d in dirs},
           "arms": rows}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "predictions.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    md = ["# Study 4 predictions (from the pilot; fixed before any main run)\n",
          f"Rule: share < {RULE['share_low']} -> NI; share >= {RULE['share_high']} -> BEHIND; "
          f"fewer than {RULE['min_pilot_successes']} successful Pn/Pf pilot runs -> no prediction.\n",
          "| model | pilot runs | successful Pn/Pf runs | model-proved | share | prediction |",
          "|---|---|---|---|---|---|"]
    for r in rows:
        sh = "--" if r["share"] is None else f"{100 * r['share']:.1f}%"
        md.append(f"| {r['model']} | {r['pilot_runs']} | {r['proof_cell_successes']} | {r['model_proved']} | {sh} "
                  f"| {r['prediction']} |")
    (OUT / "predictions.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
