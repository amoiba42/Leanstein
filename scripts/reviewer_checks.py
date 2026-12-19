"""Post-hoc checks requested in review (exploratory; reads run logs only). Writes results/reviewer_checks/.

1. time_budget.csv  For every 2x2 arm (studies 2-4): the code-row minus proof-row difference (90% family-cluster
   bootstrap CI) and the one-sided non-inferiority p at 5 points, (a) as analysed, (b) counting every run that the
   600 s inference budget stopped as a success (an upper bound for the cells that hit it), (c) dropping every
   (instance, seed) that hit the budget in any cell.
2. condition_a.csv  Study 1 condition A (independent samples, no feedback): family verified-repair rates.
3. pilot_share.csv  Study 4 pilots: model-proved share with an exact one-sided 95% upper bound, and the number of
   successful proof-cell runs with none model-proved needed to rule out a 5% or 6.5% share at that level.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import pandas as pd
from scipy import stats as SS

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from prl.analysis import stats as S  # noqa: E402
from prl.analysis.report import family_scores, load_runs  # noqa: E402
from prl.analysis.study2 import CODE_CELLS, PROOF_CELLS, _paired  # noqa: E402

KINDS = ("mutant", "natural")
ARMS = [("2", "VERINA", ["s2-main-2b", "s2-main-4b", "s2-main-gemma"]),
        ("3", "VeriBench", ["s3-main-2b", "s3-main-4b"]), ("3", "VeriBench", ["s3-main-4b-q8"]),
        ("3", "VeriBench", ["s3-main-35b"]), ("3", "VeriBench", ["s3-main-9b-a", "s3-main-9b-b"]),
        ("4", "VeriBench", [f"s4-main-{m}-s{s}" for m in ("gemma", "phi", "dsp") for s in (11, 23, 37)])]
B, NPERM, SEED, MARGIN = 10_000, 100_000, 20261218, 0.05


def h1(df: pd.DataFrame, m: str) -> dict:
    fams, x, y = _paired(df, CODE_CELLS, PROOF_CELLS, m, KINDS)
    d, lo, hi = S.cluster_bootstrap_diff(x, y, B=B, seed=SEED, level=0.90)
    _, p = S.signflip_test(x + MARGIN, y, n_perm=NPERM, seed=SEED, alternative="greater")
    return {"families": len(fams), "diff": d, "ci90_lo": lo, "ci90_hi": hi, "p_noninf_5": p}


def upper(k: int, n: int, level: float = 0.95) -> float:
    return 1.0 if k >= n else float(SS.beta.ppf(level, k + 1, n - k))


def main() -> int:
    out = ROOT / "results" / "reviewer_checks"
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for study, bench, dirs in ARMS:
        df = load_runs([ROOT / "runs" / d for d in dirs])
        df = df[df.split == "main"]
        for m in sorted(df.model.unique()):
            dm = df[df.model == m]
            hit = dm.success.eq(False) & dm.stop_reason.eq("infer_time")
            r = {"study": study, "benchmark": bench, "model": m, "runs": len(dm),
                 "time_stopped": int(hit.sum()),
                 "time_stopped_code": int((hit & dm.condition.isin(CODE_CELLS)).sum()),
                 "time_stopped_proof": int((hit & dm.condition.isin(PROOF_CELLS)).sum())}
            r |= {f"asis_{k}": v for k, v in h1(dm, m).items()}
            up = dm.copy()
            up.loc[hit, "success"] = True
            r |= {f"bound_{k}": v for k, v in h1(up, m).items()}
            bad = set(zip(dm[hit].instance_id, dm[hit].seed, strict=True))
            keep = ~pd.Series(list(zip(dm.instance_id, dm.seed, strict=True)), index=dm.index).isin(bad)
            r |= {f"drop_{k}": v for k, v in h1(dm[keep], m).items()}
            rows.append(r)
            print(f"study {study} {m:24s} stopped {r['time_stopped']:4d} (code {r['time_stopped_code']}, proof "
                  f"{r['time_stopped_proof']})  as-is {100*r['asis_diff']:+.1f} [{100*r['asis_ci90_lo']:+.1f},"
                  f"{100*r['asis_ci90_hi']:+.1f}] p={r['asis_p_noninf_5']:.5f}  bound {100*r['bound_diff']:+.1f} "
                  f"[{100*r['bound_ci90_lo']:+.1f},{100*r['bound_ci90_hi']:+.1f}] p={r['bound_p_noninf_5']:.5f}  "
                  f"drop {100*r['drop_diff']:+.1f} p={r['drop_p_noninf_5']:.5f}")
    pd.DataFrame(rows).to_csv(out / "time_budget.csv", index=False, lineterminator="\n")

    s1 = load_runs([ROOT / "runs" / d for d in ("main", "main-gemma", "main-goedel")])
    s1 = s1[s1.split == "main"]
    arows = []
    for m in sorted(s1.model.unique()):
        for c in ("A", "B", "BP", "C"):
            fs = family_scores(s1, c, m, KINDS)
            if fs.empty:
                continue
            sub = s1[(s1.model == m) & (s1.condition == c)]
            arows.append({"model": m, "condition": c, "families": len(fs), "family_rate": float(fs.mean()),
                          "runs": len(sub), "run_success": float(sub.success.mean())})
    pd.DataFrame(arows).to_csv(out / "condition_a.csv", index=False, lineterminator="\n")
    print(pd.DataFrame(arows).to_string(index=False))

    prows = []
    for m in ("gemma", "phi", "dsp"):
        p = load_runs([ROOT / "runs" / f"s4-pilot-{m}"])
        s = p[p.condition.isin(PROOF_CELLS) & p.success]
        k, n = int((s.proof_source == "model").sum()), len(s)
        prows.append({"model": m, "model_proved": k, "proof_successes": n, "share": k / n,
                      "upper95": upper(k, n)})
    need = {f"n_zero_needed_rule_out_{t}": math.ceil(math.log(0.05) / math.log(1 - t)) for t in (0.05, 0.065)}
    pr = pd.DataFrame(prows).assign(**need)
    pr.to_csv(out / "pilot_share.csv", index=False, lineterminator="\n")
    print(pr.to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
