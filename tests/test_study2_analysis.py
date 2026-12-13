"""Study 2 analysis on synthetic runs: H1 non-inferiority, H2 cost ratio, Holm, secondary rows."""
import numpy as np
import pandas as pd
import pytest

from prl.analysis import study2 as S2

CFG = {"analysis": {"bootstrap": 2000, "permutations": 2000, "seed": 99, "alpha": 0.05,
                    "study2": {"margin": 0.05}, "power": {"sims": 20, "permutations": 199, "seed": 1}},
       "models": {"primary": ["m1", "m2"], "secondary": []}}


def _runs(rates: dict[str, float], tokens: dict[str, int], n_fam=60, seeds=(11, 23, 37), model="m1", seed=0):
    rng = np.random.default_rng(seed)
    base = rng.random(n_fam)  # shared family difficulty -> paired structure
    rows = []
    for c, r in rates.items():
        for f in range(n_fam):
            for s in seeds:
                ok = bool(base[f] < r)
                rows.append({"condition": c, "model": model, "family_id": f"f{f}", "seed": s, "kind": "mutant",
                             "split": "main", "success": ok, "total_tokens": tokens[c], "infer_s_total": 1.0,
                             "proof_source": "portfolio" if ok else None, "instance_id": f"f{f}_i"})
    return pd.DataFrame(rows)


def _write(tmp_path, df):
    d = tmp_path / "s"
    d.mkdir(exist_ok=True)
    df.to_json(d / "runs.jsonl", orient="records", lines=True)
    return d


ALL = ("Cn", "Cf", "Pn", "Pf", "C", "BP", "Cr")


def test_equal_rows_are_noninferior_and_cheaper_code_wins_h2(tmp_path):
    rates = dict.fromkeys(ALL, 0.3)
    tokens = {c: (10_000 if c in ("Cn", "Cf", "C", "Cr") else 17_000) for c in ALL}
    df = pd.concat([_runs(rates, tokens, model=m) for m in ("m1", "m2")])
    res = S2.analyze_study2([_write(tmp_path, df)], CFG)
    c = res["confirmatory"]
    assert list(c.model) == ["m1", "m2"]
    assert (c["diff"].abs() < 1e-9).all()
    assert (c.p_noninf_holm < 0.05).all()            # identical rows: well inside a 5-point margin
    assert (c.ratio < 0.7).all() and (c.p_cost_holm < 0.05).all()
    names = set(res["secondary"].comparison)
    assert "pairs: C - Cf" in names and "stuck-goal feedback: Pn - BP" in names
    assert any(n.startswith("interaction") for n in names)


def test_code_row_clearly_worse_fails_h1(tmp_path):
    rates = {**dict.fromkeys(ALL, 0.4), "Cn": 0.2, "Cf": 0.2}
    tokens = dict.fromkeys(ALL, 10_000)
    df = pd.concat([_runs(rates, tokens, model=m) for m in ("m1", "m2")])
    res = S2.analyze_study2([_write(tmp_path, df)], CFG)
    c = res["confirmatory"]
    assert (c["diff"] < -0.15).all()
    assert (c.p_noninf_holm > 0.5).all()


def test_holm_covers_both_hypotheses_and_models(tmp_path):
    rates = dict.fromkeys(ALL, 0.3)
    tokens = dict.fromkeys(ALL, 10_000)  # equal cost -> H2 not significant
    df = pd.concat([_runs(rates, tokens, model=m) for m in ("m1", "m2")])
    c = S2.analyze_study2([_write(tmp_path, df)], CFG)["confirmatory"]
    assert (c.p_cost_holm >= c.p_cost).all() and (c.p_noninf_holm >= c.p_noninf).all()
    assert (c.p_cost_holm > 0.05).all()


def test_power_runs_on_both_sources(tmp_path):
    rates = dict.fromkeys(ALL, 0.3)
    tokens = {c: (10_000 if c.startswith("C") else 17_000) for c in ALL}
    df = pd.concat([_runs(rates, tokens, model=m, n_fam=20) for m in ("m1", "m2")])
    out = S2.power_study2({"pilot": (df, S2.CODE_CELLS, S2.PROOF_CELLS), "s1": (df, ("C",), ("BP",))}, CFG, n_main=106)
    assert len(out) == 4
    assert (out.power_h1_zero > 0.9).all()  # no family-level variance in the difference: always rejects
    assert out.alpha_per_test.iloc[0] == pytest.approx(0.0125)
