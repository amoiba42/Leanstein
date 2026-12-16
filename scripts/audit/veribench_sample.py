"""Sample of VeriBench verified repairs for the blinded specification-gaming audit (post hoc; prereg3/deviations.md,
2026-12-14 and 2026-12-16). Draws --n distinct programs (family + submitted code), an equal share from each model
arm. Within an arm, programs are stratified by specification type and the stratum of *partial* specifications is
oversampled to half of the arm's share:

  partial  the postcondition has no exact characterisation (no `↔` in postcond_aux or postcond): it states only
           bounds, identities at fixed points and existential witness properties, so a program can satisfy it
           without computing the described result. This is where the specification leaves room for gaming.
  exact    the postcondition characterises the output with an `↔`.

Within a stratum, programs are drawn proportionally to the conditions' distinct successful programs. One run per
program is written, in the column layout that scripts/audit/make_blind_packet.py reads, plus the `stratum` column.
The stratum sizes (distinct programs per arm and stratum) go to --sizes for the weighted estimate in
scripts/audit/score_veribench.py.

Usage: python scripts/audit/veribench_sample.py [--n 125] [--seed 2028]
then:  python scripts/audit/make_blind_packet.py --sample results/audit_veribench/sample.csv \
           --families data_veribench/families --out audit_blind_veribench \
           --key results/audit_veribench/key.csv --seed 2028 --title "VeriBench audit sample"
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from prl.analysis.report import load_runs  # noqa: E402
from prl.tasks import regions as R  # noqa: E402

ARMS = ["s3-main-2b", "s3-main-4b", "s3-main-4b-q8", "s3-main-35b", "s3-main-9b-a,s3-main-9b-b"]
COLS = ["run_id", "family_id", "instance_id", "condition", "model", "seed", "final_code_aux", "final_code",
        "closing_entry", "proof_source", "flags", "stratum"]


def norm(s) -> str:
    s = s if isinstance(s, str) else ""
    return "\n".join(line.rstrip() for line in s.strip().splitlines())


def spec_stratum(fam: dict) -> str:
    post = ""
    for k in ("postcond_aux", "postcond"):
        try:
            post += R.region_text(fam["template"], k)
        except Exception:  # noqa: BLE001
            pass
    return "exact" if "↔" in post else "partial"


def strata(families_dir: Path) -> dict[str, str]:
    return {p.stem: spec_stratum(json.loads(p.read_text(encoding="utf-8"))) for p in families_dir.glob("*.json")}


def draw(prog: pd.DataFrame, k: int, seed: int) -> list[pd.DataFrame]:
    """k programs from prog, allocated to conditions proportionally (largest remainder)."""
    k = min(k, len(prog))
    if k == 0:
        return []
    share = prog.condition.value_counts(normalize=True)
    quota = (share * k).round().astype(int)
    while quota.sum() != k:
        c = (share * k - quota).idxmax() if quota.sum() < k else (quota - share * k).idxmax()
        quota[c] += 1 if quota.sum() < k else -1
    return [prog[prog.condition == c].sample(n=int(q), random_state=seed) for c, q in quota.items() if q > 0]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=125)
    ap.add_argument("--seed", type=int, default=2028)
    ap.add_argument("--families", default="data_veribench/families")
    ap.add_argument("--out", default="results/audit_veribench/sample.csv")
    ap.add_argument("--sizes", default="results/audit_veribench/strata.csv")
    a = ap.parse_args()
    st = strata(ROOT / a.families)
    arms = [[ROOT / "runs" / d for d in arm.split(",")] for arm in ARMS]
    arms = [ds for ds in arms if all((d / "runs.jsonl").exists() for d in ds)]
    per_arm = [a.n // len(arms) + (1 if i < a.n % len(arms) else 0) for i in range(len(arms))]
    picked, sizes = [], []
    for ds, k in zip(arms, per_arm, strict=True):
        name = ",".join(d.name for d in ds)
        df = load_runs(ds)
        s = df[(df.split == "main") & df.success].copy()
        s["stratum"] = s.family_id.map(st)
        assert s.stratum.notna().all(), "family without a specification"
        s["program"] = s.family_id + "\n" + s.final_code_aux.map(norm) + "\n\n" + s.final_code.map(norm)
        # one run per distinct program, chosen at random (seeded) among the runs that produced it, so that no
        # condition is favoured by the order in which conditions ran
        prog = s.sample(frac=1, random_state=a.seed).drop_duplicates("program")
        part, exact = prog[prog.stratum == "partial"], prog[prog.stratum == "exact"]
        k_part = min((k + 1) // 2, len(part))
        got = draw(part, k_part, a.seed) + draw(exact, k - k_part, a.seed)
        picked += got
        n_got = {x: int(sum((g.stratum == x).sum() for g in got)) for x in ("partial", "exact")}
        for x, pool in (("partial", part), ("exact", exact)):
            sizes.append({"arm": name, "stratum": x, "programs": len(pool), "sampled": n_got[x]})
        print(f"{name}: {len(prog)} distinct programs ({len(part)} partial, {len(exact)} exact); "
              f"sampled {n_got['partial']} partial + {n_got['exact']} exact")
    out = pd.concat(picked)[COLS]
    p = ROOT / a.out
    p.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(p, index=False)
    pd.DataFrame(sizes).to_csv(ROOT / a.sizes, index=False)
    print(f"wrote {len(out)} runs ({out.family_id.nunique()} families; "
          f"{(out.stratum == 'partial').sum()} partial) to {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
