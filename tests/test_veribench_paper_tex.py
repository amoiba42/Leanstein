"""scripts/veribench/paper_tex.py: every number in the study 3 macros comes from the input files."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "veribench"))
import paper_tex  # noqa: E402


def _conf(models, primary):
    return pd.DataFrame([{"model": m, "primary": primary, "families": 200, "rate_code": 0.5, "rate_proof": 0.4,
                          "margin": 0.05, "diff": 0.1, "ci90_lo": 0.02, "ci90_hi": 0.18, "p_noninf": 0.001,
                          "tps_code": 12000.0, "tps_proof": 30000.0, "p_cost": 0.0004, "p_noninf_holm": 0.004,
                          "p_cost_holm": 0.002} for m in models])


def _write(d: Path, models, primary, runs):
    d.mkdir(parents=True, exist_ok=True)
    _conf(models, primary).to_csv(d / "confirmatory.csv", index=False)
    pd.DataFrame([{"model": m, "comparison": "prompt: friendly - neutral", "families": 200, "rate_x": 0.5,
                   "rate_y": 0.45, "diff": 0.05, "ci95_lo": -0.01, "ci95_hi": 0.11, "p_two_sided": 0.2}
                  for m in models]).to_csv(d / "secondary.csv", index=False)
    pd.DataFrame([{"model": m, "condition": c, "runs": runs} for m in models for c in ("Cn", "Cf", "Pn", "Pf")]) \
        .to_csv(d / "cells.csv", index=False)


def test_study3_macros(tmp_path: Path):
    (tmp_path / "prereg3").mkdir()
    (tmp_path / "prereg3" / "power_note.json").write_text(json.dumps({"n_main": 220, "rows": [
        {"source": "pilot", "model": "qwen3.5-2b", "source_families": 19, "observed_diff": -0.0526,
         "power_h1_observed": 0.008, "power_h1_zero": 0.662, "power_h2_observed": 1.0},
        {"source": "pilot", "model": "qwen3.5-4b", "source_families": 19, "observed_diff": -0.0526,
         "power_h1_observed": 0.016, "power_h1_zero": 0.484, "power_h2_observed": 1.0}]}))
    (tmp_path / "prereg3" / "FREEZE.json").write_text(json.dumps({"digest": "ab" * 32, "frozen_at": "2026-12-11T13:42"}))
    _write(tmp_path / "results" / "study3_pilot", ["qwen3.5-2b", "qwen3.5-4b"], True, 39)
    _write(tmp_path / "results" / "study3", ["qwen3.5-2b", "qwen3.5-4b"], True, 454)
    _write(tmp_path / "results" / "study3_large", ["qwen3.5-35b-a3b"], False, 454)
    out = paper_tex.build(tmp_path, "main")
    assert "(19 scored families, 312 runs)" in out          # 2 models x 4 cells x 39
    assert "uses 3,632 runs of the primary models on 200" in out  # 2 x 4 x 454
    assert "adds 1,816 runs of Qwen3.5-35B-A3B" in out        # 4 x 454
    assert "0.008 for Qwen3.5-2B and 0.016 for Qwen3.5-4B" in out and "0.662 and 0.484" in out
    assert r"\texttt{abababababababab}" in out
    assert "Qwen3.5-35B-A3B secondary, unadjusted." in out
    # the 35B row prints its unadjusted p (0.001), primary rows their Holm p (0.004)
    assert "Qwen3.5-35B-A3B & 50.0 & 40.0 & +10.0 & [+2.0, +18.0] & 0.001" in out
    assert "Qwen3.5-2B & 50.0 & 40.0 & +10.0 & [+2.0, +18.0] & 0.004" in out
    assert out.count(r"\newcommand{\sThreeResults}") == 1 and r"\sThreePrecision}" not in out  # no precision files
