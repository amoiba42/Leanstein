"""Sample of VeriBench verified repairs for the blinded specification-gaming audit (post hoc; prereg3/deviations.md,
2026-12-14). Draws --n distinct programs (family + submitted code), an equal share from each model arm, and within
an arm proportionally to its conditions' distinct successful programs. One run per program is written, in the
column layout that scripts/audit/make_blind_packet.py reads.

Usage: python scripts/audit/veribench_sample.py [--n 125] [--seed 2028] [--out results/audit_veribench/sample.csv]
then:  python scripts/audit/make_blind_packet.py --sample results/audit_veribench/sample.csv \
           --families data_veribench/families --out audit_blind_veribench \
           --key results/audit_veribench/key.csv --seed 2028 --title "VeriBench audit sample"
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from prl.analysis.report import load_runs  # noqa: E402

ARMS = ["s3-main-2b", "s3-main-4b", "s3-main-4b-q8", "s3-main-35b", "s3-main-9b-a,s3-main-9b-b"]
COLS = ["run_id", "family_id", "instance_id", "condition", "model", "seed", "final_code_aux", "final_code",
        "closing_entry", "proof_source", "flags"]


def norm(s) -> str:
    s = s if isinstance(s, str) else ""
    return "\n".join(line.rstrip() for line in s.strip().splitlines())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=125)
    ap.add_argument("--seed", type=int, default=2028)
    ap.add_argument("--out", default="results/audit_veribench/sample.csv")
    a = ap.parse_args()
    arms = [[ROOT / "runs" / d for d in arm.split(",")] for arm in ARMS]
    arms = [ds for ds in arms if all((d / "runs.jsonl").exists() for d in ds)]
    per_arm = [a.n // len(arms) + (1 if i < a.n % len(arms) else 0) for i in range(len(arms))]
    picked = []
    for ds, k in zip(arms, per_arm, strict=True):
        df = load_runs(ds)
        s = df[(df.split == "main") & df.success].copy()
        s["program"] = s.family_id + "\n" + s.final_code_aux.map(norm) + "\n\n" + s.final_code.map(norm)
        # one run per distinct program, chosen at random (seeded) among the runs that produced it, so that no
        # condition is favoured by the order in which conditions ran
        prog = s.sample(frac=1, random_state=a.seed).drop_duplicates("program")
        share = prog.condition.value_counts(normalize=True)
        quota = (share * k).round().astype(int)
        while quota.sum() != k:   # fix rounding so the arm gets exactly k programs
            c = (share * k - quota).idxmax() if quota.sum() < k else (quota - share * k).idxmax()
            quota[c] += 1 if quota.sum() < k else -1
        for c, q in quota.items():
            if q > 0:
                picked.append(prog[prog.condition == c].sample(n=q, random_state=a.seed))
        print(f"{ds[0].name}: {len(prog)} distinct successful programs, sampled {k} ({dict(quota)})")
    out = pd.concat(picked)[COLS]
    p = ROOT / a.out
    p.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(p, index=False)
    print(f"wrote {len(out)} runs ({out.family_id.nunique()} families) to {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
