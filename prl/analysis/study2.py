"""Study 2 (prereg2): the 2x2 ablation {code only, code + proof} x {neutral, automation-friendly prompt}.

Confirmatory, per primary model, on the `main` split, primary bug pool, Holm over the 2 x (number of primary
models) tests (prereg2/analysis_plan.md):

* H1 (non-inferiority, success): the code-only row (mean of the Cn and Cf family scores) is not worse than the
  code + proof row (mean of Pn and Pf) by more than the margin. Test: one-sided paired sign-flip permutation test
  of (code + margin) against proof on family scores; reported with the 90% and 95% family-cluster bootstrap CI.
* H2 (superiority, cost): tokens per verified repair (sum of run tokens / number of successful runs, both cells of
  a row pooled) are lower for the code-only row. Test: family-cluster bootstrap of the ratio code / proof; one-sided
  p = (#{ratio* >= 1} + 1) / (B + 1).

Secondary (two-sided, unadjusted, 95% CI): prompt effect (Cf, Pf vs Cn, Pn), interaction, pairs (C vs Cf),
stuck-goal feedback for a proof-writing model (Pn vs BP), the study 1 anchor C vs BP, and the exploratory Cr vs Cf.

The family score is study 1's: mean over seeds of "any instance of the family solved".
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from prl.analysis import stats as S
from prl.analysis.report import family_scores, load_runs

CODE_CELLS = ("Cn", "Cf")
PROOF_CELLS = ("Pn", "Pf")
SECONDARY = [  # (name, x conditions, y conditions); x and y are averaged over their cells
    ("prompt: friendly - neutral", ("Cf", "Pf"), ("Cn", "Pn")),
    ("prompt, code only: Cf - Cn", ("Cf",), ("Cn",)),
    ("prompt, code + proof: Pf - Pn", ("Pf",), ("Pn",)),
    ("pairs: C - Cf", ("C",), ("Cf",)),
    ("stuck-goal feedback: Pn - BP", ("Pn",), ("BP",)),
    ("anchor (study 1): C - BP", ("C",), ("BP",)),
    ("code only (Cf) - BP", ("Cf",), ("BP",)),
    ("exploratory: Cr - Cf", ("Cr",), ("Cf",)),
]


def row_scores(df: pd.DataFrame, cells: tuple[str, ...], model: str, kinds: tuple[str, ...]) -> pd.Series:
    """Mean of the cells' family scores, over families present in every cell."""
    parts = [family_scores(df, c, model, kinds) for c in cells]
    if any(p.empty for p in parts):
        return pd.Series(dtype=float)
    fams = sorted(set.intersection(*(set(p.index) for p in parts)))
    return pd.concat([p.loc[fams] for p in parts], axis=1).mean(axis=1)


def _paired(df, xs, ys, model, kinds) -> tuple[list[str], np.ndarray, np.ndarray]:
    sx, sy = row_scores(df, xs, model, kinds), row_scores(df, ys, model, kinds)
    fams = sorted(set(sx.index) & set(sy.index))
    return fams, sx.loc[fams].to_numpy(float), sy.loc[fams].to_numpy(float)


def noninferiority(x: np.ndarray, y: np.ndarray, margin: float, *, B: int, n_perm: int, seed: int) -> dict[str, Any]:
    _, p = S.signflip_test(x + margin, y, n_perm=n_perm, seed=seed, alternative="greater")
    d, lo90, hi90 = S.cluster_bootstrap_diff(x, y, B=B, seed=seed, level=0.90)
    _, lo95, hi95 = S.cluster_bootstrap_diff(x, y, B=B, seed=seed, level=0.95)
    return {"diff": d, "ci90_lo": lo90, "ci90_hi": hi90, "ci95_lo": lo95, "ci95_hi": hi95, "p_noninf": p}


def family_cost(df: pd.DataFrame, cells: tuple[str, ...], model: str, kinds: tuple[str, ...]) -> pd.DataFrame:
    sub = df[df.condition.isin(cells) & (df.model == model) & df.kind.isin(kinds)]
    g = sub.groupby("family_id").agg(tokens=("total_tokens", "sum"), succ=("success", "sum"), runs=("success", "size"))
    return g


def cost_ratio_test(fc: pd.DataFrame, fp: pd.DataFrame, *, B: int, seed: int) -> dict[str, Any]:
    fams = sorted(set(fc.index) & set(fp.index))
    a = fc.loc[fams, ["tokens", "succ"]].to_numpy(float)
    b = fp.loc[fams, ["tokens", "succ"]].to_numpy(float)

    def tps(m):
        return m[..., 0].sum(-1) / np.maximum(m[..., 1].sum(-1), 1e-9)

    obs_c, obs_p = float(tps(a)), float(tps(b))
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(fams), size=(B, len(fams)))
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = tps(a[idx]) / tps(b[idx])
    ratio = ratio[np.isfinite(ratio)]
    lo, hi = np.quantile(ratio, [0.025, 0.975]) if len(ratio) else (np.nan, np.nan)
    p = float(((ratio >= 1).sum() + 1) / (len(ratio) + 1)) if len(ratio) else 1.0
    return {"tps_code": obs_c, "tps_proof": obs_p, "ratio": obs_c / obs_p if obs_p else np.nan,
            "ratio_ci95_lo": float(lo), "ratio_ci95_hi": float(hi), "p_cost": p,
            "succ_code": int(a[:, 1].sum()), "succ_proof": int(b[:, 1].sum())}


def analyze_study2(study_dirs: list[Path], cfg: dict, *, models: list[str] | None = None,
                   kinds: tuple[str, ...] = ("mutant", "natural"), split: str = "main") -> dict[str, Any]:
    df = load_runs(study_dirs)
    if df.empty:
        raise RuntimeError(f"no runs in {study_dirs}")
    df = df[df.split == split]
    a = cfg["analysis"]
    s2 = a.get("study2", {})
    margin = float(s2.get("margin", 0.05))
    B, n_perm, seed = int(a["bootstrap"]), int(a["permutations"]), int(a["seed"])
    primary = list(cfg["models"]["primary"])
    models = models or [m for m in [*primary, *cfg["models"].get("secondary", [])] if m in set(df.model)]
    conf, rows_sec, cells = [], [], []
    for m in models:
        for c in sorted(set(df[df.model == m].condition)):
            sc = family_scores(df, c, m, kinds)
            sub = df[(df.condition == c) & (df.model == m) & df.kind.isin(kinds)]
            pb = sub[sub.success]
            cells.append({"model": m, "condition": c, "families": len(sc), "family_rate": float(sc.mean()),
                          "runs": len(sub), "run_success": float(sub.success.mean()),
                          "tokens_per_run": float(sub.total_tokens.mean()),
                          "tokens_per_success": float(sub.total_tokens.sum() / max(1, sub.success.sum())),
                          "infer_s_per_run": float(sub.infer_s_total.mean()),
                          "proved_by_model": int((pb.proof_source == "model").sum()) if "proof_source" in pb else None,
                          "successes": int(sub.success.sum())})
        if not all(c in set(df[df.model == m].condition) for c in CODE_CELLS + PROOF_CELLS):
            continue
        fams, x, y = _paired(df, CODE_CELLS, PROOF_CELLS, m, kinds)
        h1 = noninferiority(x, y, margin, B=B, n_perm=n_perm, seed=seed)
        h2 = cost_ratio_test(family_cost(df, CODE_CELLS, m, kinds), family_cost(df, PROOF_CELLS, m, kinds), B=B, seed=seed)
        conf.append({"model": m, "primary": m in primary, "families": len(fams), "rate_code": float(x.mean()),
                     "rate_proof": float(y.mean()), "margin": margin, **h1, **h2})
        for name, xs, ys in SECONDARY:
            if not all(c in set(df[df.model == m].condition) for c in xs + ys):
                continue
            f2, x2, y2 = _paired(df, xs, ys, m, kinds)
            d, lo, hi = S.cluster_bootstrap_diff(x2, y2, B=B, seed=seed)
            _, p = S.signflip_test(x2, y2, n_perm=n_perm, seed=seed, alternative="two-sided")
            rows_sec.append({"model": m, "comparison": name, "families": len(f2), "rate_x": float(x2.mean()),
                             "rate_y": float(y2.mean()), "diff": d, "ci95_lo": lo, "ci95_hi": hi, "p_two_sided": p})
    # interaction: (Cf - Cn) - (Pf - Pn), same families
    for m in models:
        need = ("Cn", "Cf", "Pn", "Pf")
        if not all(c in set(df[df.model == m].condition) for c in need):
            continue
        ss = [family_scores(df, c, m, kinds) for c in need]
        fams = sorted(set.intersection(*(set(s.index) for s in ss)))
        cn, cf, pn, pf = (s.loc[fams].to_numpy(float) for s in ss)
        d, lo, hi = S.cluster_bootstrap_diff(cf - cn, pf - pn, B=B, seed=seed)
        _, p = S.signflip_test(cf - cn, pf - pn, n_perm=n_perm, seed=seed, alternative="two-sided")
        rows_sec.append({"model": m, "comparison": "interaction: (Cf-Cn) - (Pf-Pn)", "families": len(fams),
                         "rate_x": float(np.mean(cf - cn)), "rate_y": float(np.mean(pf - pn)), "diff": d,
                         "ci95_lo": lo, "ci95_hi": hi, "p_two_sided": p})
    cdf = pd.DataFrame(conf)
    if not cdf.empty:
        prim = cdf[cdf.primary]
        pv = list(prim.p_noninf) + list(prim.p_cost)
        adj = S.holm(pv) if pv else []
        k = len(prim)
        cdf.loc[prim.index, "p_noninf_holm"] = adj[:k]
        cdf.loc[prim.index, "p_cost_holm"] = adj[k:]
    return {"confirmatory": cdf, "secondary": pd.DataFrame(rows_sec), "cells": pd.DataFrame(cells),
            "margin": margin, "kinds": kinds, "split": split, "n_runs": int(len(df))}


# ------------------------------------------------------------------------------------------------ power


def _power_h1(pairs: np.ndarray, n: int, margin: float, alpha: float, *, shift: float, sims: int, n_perm: int,
              seed: int) -> float:
    """pairs: (F, 2) family scores (code row, proof row). Resample n families, shift the code row so the true mean
    difference equals `shift` (None keeps the observed), and count one-sided non-inferiority rejections."""
    rng = np.random.default_rng(seed)
    d0 = pairs[:, 0] - pairs[:, 1]
    d0 = d0 - d0.mean() + shift
    hits = 0
    for i in range(sims):
        d = d0[rng.integers(0, len(d0), n)] + margin
        _, p = S.signflip_test(d, np.zeros_like(d), n_perm=n_perm, seed=seed + i, alternative="greater")
        hits += p < alpha
    return hits / sims


def _power_h2(fc: np.ndarray, fp: np.ndarray, n: int, alpha: float, *, sims: int, B: int, seed: int) -> float:
    """fc, fp: (F, 2) per-family [tokens, successes] for the code and proof rows (same families)."""
    rng = np.random.default_rng(seed)
    hits = 0
    for _ in range(sims):
        pick = rng.integers(0, len(fc), n)
        a, b = fc[pick], fp[pick]
        idx = rng.integers(0, n, size=(B, n))
        with np.errstate(divide="ignore", invalid="ignore"):
            r = (a[idx, 0].sum(1) / a[idx, 1].sum(1)) / (b[idx, 0].sum(1) / b[idx, 1].sum(1))
        r = r[np.isfinite(r)]
        p = ((r >= 1).sum() + 1) / (len(r) + 1)
        hits += p < alpha
    return hits / sims


def power_study2(sources: dict[str, tuple[pd.DataFrame, tuple[str, ...], tuple[str, ...]]], cfg: dict, *,
                 n_main: int, kinds: tuple[str, ...] = ("mutant", "natural")) -> pd.DataFrame:
    """sources: name -> (runs, code cells, proof cells). Simulates H1 at true differences observed / 0 / -2 points
    and H2 at the observed costs, at alpha / (2 x primary models), the Bonferroni bound of Holm."""
    a = cfg["analysis"]
    pw = a.get("power", {})
    s2 = a.get("study2", {})
    margin = float(s2.get("margin", 0.05))
    sims, n_perm, seed = int(pw.get("sims", 500)), int(pw.get("permutations", 999)), int(pw.get("seed", 4242))
    primary = list(cfg["models"]["primary"])
    alpha = float(a["alpha"]) / (2 * len(primary))
    rows = []
    for name, (df, xc, yc) in sources.items():
        for m in primary:
            fams, x, y = _paired(df, xc, yc, m, kinds)
            if not fams:
                continue
            pairs = np.c_[x, y]
            obs = float((x - y).mean())
            fc, fp = family_cost(df, xc, m, kinds), family_cost(df, yc, m, kinds)
            common = sorted(set(fc.index) & set(fp.index))
            row = {"source": name, "model": m, "source_families": len(fams), "observed_diff": obs,
                   "n_main": n_main, "alpha_per_test": alpha, "margin": margin}
            for label, sh in (("observed", obs), ("zero", 0.0), ("minus2", -0.02)):
                row[f"power_h1_{label}"] = _power_h1(pairs, n_main, margin, alpha, shift=sh, sims=sims,
                                                     n_perm=n_perm, seed=seed)
            row["power_h2_observed"] = _power_h2(fc.loc[common, ["tokens", "succ"]].to_numpy(float),
                                                 fp.loc[common, ["tokens", "succ"]].to_numpy(float), n_main, alpha,
                                                 sims=sims, B=999, seed=seed)
            rows.append(row)
    return pd.DataFrame(rows)
