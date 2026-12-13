"""Study 2 pre-freeze power note (run with PRL_PREREG=prereg2, on IREL).

Two sources for the code-only and code + proof rows, because the study 2 pilot (20 families, one seed) is small:
  pilot   - the study 2 pilot itself: rows (Cn, Cf) vs (Pn, Pf);
  study1  - study 1's confirmatory runs: C vs BP (the closest study 1 analogue of the two rows).
H1 is simulated at the observed difference, at 0 and at -2 points; H2 at the observed token costs. Writes
prereg2/power_note.json (frozen with prereg2) and results/study2/power_note.md.

Usage: PRL_PREREG=prereg2 python scripts/study2_power.py --pilot runs/s2-pilot-2b,runs/s2-pilot-4b \
           --study1 /scratch/inesh/Leanstein/runs/main
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from prl.analysis.report import _md_table, load_runs  # noqa: E402
from prl.analysis.study2 import CODE_CELLS, PROOF_CELLS, power_study2  # noqa: E402
from prl.config import PATHS, ensure_dir, read_json, study_config  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", required=True, help="comma-separated pilot study dirs")
    ap.add_argument("--study1", default="", help="comma-separated study 1 dirs (main split runs)")
    # study 3 reuses this script; the defaults are study 2's (106 = confirmatory families with a buggy instance in
    # the primary pool, study 1's split and pool)
    ap.add_argument("--n-main", type=int, default=106)
    ap.add_argument("--kinds", default="mutant,natural")
    ap.add_argument("--name", default="study2")
    a = ap.parse_args()
    cfg = study_config()
    n_main = a.n_main
    pilot = load_runs([Path(p) for p in a.pilot.split(",")])
    sources = {"pilot": (pilot, CODE_CELLS, PROOF_CELLS)}
    if a.study1:
        s1 = load_runs([Path(p) for p in a.study1.split(",")])
        sources["study1"] = (s1[s1.split == "main"], ("C",), ("BP",))
    df = power_study2(sources, cfg, n_main=n_main, kinds=tuple(a.kinds.split(",")))
    note = {"test_h1": "one-sided paired sign-flip of (code row + margin) vs proof row, family scores",
            "test_h2": "family-cluster bootstrap of tokens-per-verified-repair ratio, one-sided",
            "n_main": n_main, "margin": float(cfg["analysis"]["study2"]["margin"]),
            "alpha_per_test": float(df.alpha_per_test.iloc[0]) if len(df) else None,
            "sims": int(cfg["analysis"]["power"]["sims"]), "rows": df.to_dict(orient="records"),
            "pilot_dirs": a.pilot, "study1_dirs": a.study1, "kinds": a.kinds}
    (PATHS.prereg / "power_note.json").write_text(json.dumps(note, indent=1, sort_keys=True), encoding="utf-8")
    out = ensure_dir(PATHS.results / a.name)
    (out / "power_note.md").write_text(
        f"# {a.name.replace('study', 'Study ')} pre-freeze power note\n\n"
        f"H1: non-inferiority of the code-only row to the code + proof row at a margin of "
        f"{note['margin']*100:.0f} points; H2: lower tokens per verified repair. Each simulated at "
        f"alpha/4 = {note['alpha_per_test']} (Bonferroni bound of Holm over 2 hypotheses x 2 primary models), "
        f"{note['n_main']} families, {note['sims']} simulated studies, bug kinds {a.kinds}. `pilot` = pilot rows; "
        "`study1` = "
        "study 1 C vs BP as a proxy. H1 power is given at the observed difference, at 0 and at -2 points.\n\n"
        + _md_table(df), encoding="utf-8")
    print(_md_table(df))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
