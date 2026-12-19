"""Study 5 analysis (prereg5/analysis_plan.md). Frozen with the plan, before any study 5 run.

Usage (from the study 5 code folder, PRL_PREREG=prereg5):
  python prereg5/analysis/analyze.py --k 'runs/s5-*' --study3 runs
Reads the cascade runs and study 3's Cn/Cf/Pn/Pf runs of the same models; writes results/study5/
{confirmatory,secondary,phases}.csv and summary.md.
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
from prl.analysis.study2 import _paired, cost_ratio_test, family_cost, noninferiority  # noqa: E402
from prl.config import load_yaml  # noqa: E402

CFG = load_yaml(ROOT / "prereg5" / "study.yaml")
A = CFG["analysis"]
B, N_PERM, SEED, ALPHA = int(A["bootstrap"]), int(A["permutations"]), int(A["seed"]), float(A["alpha"])
MARGIN = float(A["study2"]["margin"])
KINDS = ("mutant", "natural")
CODE, PROOF, K = ("Cn", "Cf"), ("Pn", "Pf"), ("K",)
PRIMARY = list(CFG["models"]["primary"])
SECONDARY = list(CFG["models"]["secondary"])
S3_DIRS = {"qwen3.5-2b": ["s3-main-2b"], "qwen3.5-4b": ["s3-main-4b"], "qwen3.5-9b": ["s3-main-9b-a", "s3-main-9b-b"],
           "qwen3.5-35b-a3b": ["s3-main-35b"]}
OUT = ROOT / "results" / "study5"


def md_table(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    rows = [[f"{v:.4f}" if isinstance(v, float) else str(v) for v in r] for r in df.itertuples(index=False)]
    return "\n".join(["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)] + ["| " + " | ".join(r) + " |" for r in rows])


def load(k_glob: str, s3_root: Path) -> pd.DataFrame:
    kd = [Path(p) for p in sorted(glob.glob(k_glob)) if (Path(p) / "runs.jsonl").exists()]
    k = load_runs(kd)
    k = k[(k.split == "main") & (k.condition == "K")]
    parts = [k]
    for m in sorted(set(k.model)):
        s3 = load_runs([s3_root / d for d in S3_DIRS[m]])
        s3 = s3[(s3.split == "main") & s3.condition.isin(CODE + PROOF) & (s3.model == m)]
        # pair on the seeds K ran with (35B: seed 11 only)
        s3 = s3[s3.seed.isin(set(k[k.model == m].seed))]
        parts.append(s3)
    return pd.concat(parts, ignore_index=True)


def two_sided(df, xs, ys, m):
    fams, x, y = _paired(df, xs, ys, m, KINDS)
    d, lo, hi = S.cluster_bootstrap_diff(x, y, B=B, seed=SEED, level=0.95)
    _, p = S.signflip_test(x, y, n_perm=N_PERM, seed=SEED, alternative="two-sided")
    return {"families": len(fams), "diff": d, "ci95_lo": lo, "ci95_hi": hi, "p_two_sided": p}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", default="runs/s5-*")
    ap.add_argument("--study3", default="runs")
    a = ap.parse_args()
    df = load(a.k, Path(a.study3))
    OUT.mkdir(parents=True, exist_ok=True)
    conf, sec, ph = [], [], []
    for m in PRIMARY + SECONDARY:
        if m not in set(df[df.condition == "K"].model):
            continue
        fams, x, y = _paired(df, K, PROOF, m, KINDS)
        ni = noninferiority(x, y, MARGIN, B=B, n_perm=N_PERM, seed=SEED)
        c = cost_ratio_test(family_cost(df, K, m, KINDS), family_cost(df, PROOF, m, KINDS), B=B, seed=SEED)
        conf.append({"model": m, "primary": m in PRIMARY, "families": len(fams), "rate_K": float(x.mean()),
                     "rate_proof_row": float(y.mean()), "diff": ni["diff"], "ci90_lo": ni["ci90_lo"],
                     "ci90_hi": ni["ci90_hi"], "p_noninf": ni["p_noninf"], "token_ratio": c["ratio"],
                     "ratio_ci95_lo": c["ratio_ci95_lo"], "ratio_ci95_hi": c["ratio_ci95_hi"], "p_cost": c["p_cost"]})
        for name, ys in (("K - code row", CODE), ("K - Cf", ("Cf",)), ("K - Pf", ("Pf",)), ("K - proof row", PROOF)):
            sec.append({"model": m, "contrast": name, **two_sided(df, K, ys, m)})
        cc = cost_ratio_test(family_cost(df, K, m, KINDS), family_cost(df, CODE, m, KINDS), B=B, seed=SEED)
        sec.append({"model": m, "contrast": "token ratio K / code row", "diff": cc["ratio"],
                    "ci95_lo": cc["ratio_ci95_lo"], "ci95_hi": cc["ratio_ci95_hi"]})
        km = df[(df.condition == "K") & (df.model == m)]
        att = []
        for d in sorted({Path(p) for p in glob.glob(a.k)}):
            f = d / "attempts.jsonl"
            if f.exists():
                t = pd.read_json(f, lines=True)
                att.append(t[(t.model == m) & (t.condition == "K")])
        at = pd.concat(att, ignore_index=True) if att else pd.DataFrame()
        switched = set(at[at.get("feedback_kind", pd.Series(dtype=str)) == "cascade_switch"].run_id) if len(at) else set()
        succ = km[km.success]
        succ_phase = {}
        if len(at):
            last = at[at.success].set_index("run_id")["phase"] if "phase" in at else pd.Series(dtype=str)
            succ_phase = last.value_counts().to_dict()
        ph.append({"model": m, "runs": len(km), "successes": int(km.success.sum()),
                   "switched_runs": len(switched & set(km.run_id)),
                   "successes_code_phase": int(succ_phase.get("Cf", 0)),
                   "successes_proof_phase": int(succ_phase.get("Pf", 0)),
                   "successes_model_proof": int((succ.proof_source == "model").sum()),
                   "successes_portfolio_proof": int((succ.proof_source == "portfolio").sum())})
    cf = pd.DataFrame(conf)
    prim = cf[cf.primary]
    adj = S.holm(list(prim.p_noninf) + list(prim.p_cost))
    cf.loc[prim.index, "p_noninf_holm"] = adj[: len(prim)]
    cf.loc[prim.index, "p_cost_holm"] = adj[len(prim):]
    cf["H5a_noninferior"] = np.where(cf.primary, cf.p_noninf_holm < ALPHA, cf.p_noninf < ALPHA)
    cf["H5b_cheaper"] = np.where(cf.primary, cf.p_cost_holm < ALPHA, cf.p_cost < ALPHA)
    sc, pp = pd.DataFrame(sec), pd.DataFrame(ph)
    for name, t in (("confirmatory", cf), ("secondary", sc), ("phases", pp)):
        t.to_csv(OUT / f"{name}.csv", index=False, lineterminator="\n")
    md = ["# Study 5: the cascade K (prereg5/analysis_plan.md)", "", "## Confirmatory (Holm over the primary models)", "",
          md_table(cf), "", "## Secondary", "", md_table(sc), "", "## Phases", "", md_table(pp), ""]
    (OUT / "summary.md").write_text("\n".join(md), encoding="utf-8", newline="\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
