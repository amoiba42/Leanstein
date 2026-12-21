"""Study 6, step 1: predictions from the calibration share (prereg6/analysis_plan.md). Run BEFORE the freeze; its
output (predictions.json in this prereg folder) is frozen with the plan.

The calibration share of an arm is study 4's model-proved share, measured on the existing main-split runs of the same
model and benchmark (study 3 on VeriBench, study 2 on VERINA), restricted to NATURAL-bug instances, because study 6's
bug pool is natural bugs only. Its successful Pn/Pf runs, the share and the rule's prediction are written per arm.

Usage (from the study 6 code folder of the benchmark):
  python prereg6/analysis/calibrate.py --arm qwen3.5-2b=/abs/run/dir[,/abs/dir2] --arm ...
"""
from __future__ import annotations

import argparse
import hashlib
import json

from common import BENCH, PREREG, RULE, dirs, load_runs, model_proved, predict


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", action="append", required=True, help="model=comma-separated run dirs")
    a = ap.parse_args()
    arms = []
    for spec in a.arm:
        m, ds = spec.split("=", 1)
        dd = dirs(ds)
        df = load_runs(dd)
        df = df[(df.split == "main") & (df.model == m)]
        k, n = model_proved(df, m, ("natural",))
        km, nm = model_proved(df, m, ("mutant",))
        arms.append({"model": m, "calibration_dirs": [str(d) for d in dd],
                     "runs_sha256": {str(d): hashlib.sha256((d / "runs.jsonl").read_bytes()).hexdigest() for d in dd},
                     "natural_proof_successes": n, "natural_model_proved": k, "share": (k / n) if n else None,
                     "mutant_proof_successes": nm, "mutant_model_proved": km,
                     "prediction": predict(k, n)})
    rec = {"benchmark": BENCH, "rule": {x: RULE[x] for x in ("share_low", "share_high", "min_pilot_successes")},
           "share_on": "natural-bug instances of the main split, Pn and Pf, successful runs", "arms": arms}
    (PREREG / "predictions.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    for r in arms:
        sh = "--" if r["share"] is None else f"{100 * r['share']:.2f}%"
        print(f"{BENCH} {r['model']}: {r['natural_model_proved']}/{r['natural_proof_successes']} = {sh} -> "
              f"{r['prediction']} (mutants {r['mutant_model_proved']}/{r['mutant_proof_successes']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
