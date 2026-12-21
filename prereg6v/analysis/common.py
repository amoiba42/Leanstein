"""Shared definitions for the study 6 analysis (frozen with prereg6/ and prereg6v/)."""
from __future__ import annotations

import glob
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from prl.analysis.report import load_runs  # noqa: E402,F401
from prl.config import load_yaml  # noqa: E402

PREREG = Path(__file__).resolve().parents[1]          # prereg6 (VeriBench) or prereg6v (VERINA)
BENCH = "verina" if PREREG.name.endswith("v") else "veribench"
CODE_CELLS = ("Cn", "Cf")
PROOF_CELLS = ("Pn", "Pf")
K_CELLS = ("K",)
CFG = load_yaml(PREREG / "study.yaml")
A = CFG["analysis"]
RULE = A["study4"]
MARGIN = float(A["study2"]["margin"])
B, N_PERM, SEED, ALPHA = int(A["bootstrap"]), int(A["permutations"]), int(A["seed"]), float(A["alpha"])
PRIMARY = list(CFG["models"]["primary"]) + list(CFG["models"].get("conditional") or [])
SECONDARY = list(CFG["models"].get("secondary") or [])


def dirs(spec: str) -> list[Path]:
    """Comma-separated run folders or globs (absolute or relative to the code folder)."""
    out: list[Path] = []
    for part in [p.strip() for p in spec.split(",") if p.strip()]:
        base = part if os.path.isabs(part) else str(ROOT / part)
        out += [Path(p) for p in sorted(glob.glob(base))] if any(c in part for c in "*?[") else [Path(base)]
    missing = [p for p in out if not (p / "runs.jsonl").exists()]
    if missing:
        sys.exit(f"run logs missing: {missing}")
    return out


def model_proved(df, model: str, kinds: tuple[str, ...]) -> tuple[int, int]:
    """(k, n): successful Pn/Pf runs whose proof the model wrote, and all successful Pn/Pf runs."""
    s = df[(df.model == model) & df.condition.isin(PROOF_CELLS) & df.kind.isin(kinds) & df.success]
    return int((s.proof_source == "model").sum()), int(len(s))


def predict(k: int, n: int) -> str:
    """Study 4's rule, unchanged."""
    if n < int(RULE["min_pilot_successes"]):
        return "none (too few calibration successes)"
    s = k / n
    if s < float(RULE["share_low"]):
        return "NI"
    if s >= float(RULE["share_high"]):
        return "BEHIND"
    return "none (share between thresholds)"
