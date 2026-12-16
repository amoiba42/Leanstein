"""Shared definitions for the study 4 analysis (frozen with prereg4/)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from prl.analysis.report import load_runs  # noqa: E402,F401
from prl.config import load_yaml  # noqa: E402

KINDS = ("mutant", "natural")          # study 3's confirmatory bug pool (natural ∪ mutant)
CODE_CELLS = ("Cn", "Cf")
PROOF_CELLS = ("Pn", "Pf")
CFG = load_yaml(ROOT / "prereg4" / "study.yaml")
MODELS = list(CFG["models"]["primary"])
A = CFG["analysis"]
RULE = A["study4"]
MARGIN = float(A["study2"]["margin"])
OUT = ROOT / "results" / "study4"


def study_dirs(spec: str) -> list[Path]:
    """Comma-separated run folders, or a glob such as runs/s4-main-*."""
    out: list[Path] = []
    for part in spec.split(","):
        part = part.strip()
        out += sorted(ROOT.glob(part)) if any(c in part for c in "*?[") else [ROOT / part]
    missing = [p for p in out if not (p / "runs.jsonl").exists()]
    if missing:
        sys.exit(f"run logs missing: {missing}")
    return out


def model_proved(df, model: str) -> tuple[int, int]:
    """(k, n): successful Pn/Pf runs whose proof the model wrote, and all successful Pn/Pf runs."""
    s = df[(df.model == model) & df.condition.isin(PROOF_CELLS) & df.kind.isin(KINDS) & df.success]
    return int((s.proof_source == "model").sum()), int(len(s))
