"""Exploratory equivalence check for C vs BP (two one-sided tests via a 90% family-cluster bootstrap CI).

Study 1 pre-registered a superiority test (C > BP), which had power 0.08 at 4B. A tie in a superiority test is not
evidence of equivalence. This script asks the other question: for which margin d would C and BP count as
equivalent, i.e. the 90% CI of (C - BP) lies inside (-d, +d)? The margin was NOT pre-registered, so the result is
exploratory and only sets the margin for the next, pre-registered study.

    uv run python scripts/equivalence_check.py
"""
from __future__ import annotations

import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from reverify import _lines  # noqa: E402

from prl.analysis.stats import cluster_bootstrap_diff  # noqa: E402


def family_scores(study: str) -> dict:
    """(model, cond) -> {family: mean over seeds of any-instance-solved}."""
    solved = defaultdict(bool)
    for r in _lines(ROOT / "runs" / study / "runs.jsonl"):
        solved[(r["model"], r["condition"], r["seed"], r["family_id"])] |= bool(r["success"])
    acc = defaultdict(lambda: defaultdict(list))
    for (m, c, _s, f), v in solved.items():
        acc[(m, c)][f].append(float(v))
    return {k: {f: float(np.mean(v)) for f, v in fs.items()} for k, fs in acc.items()}


def main() -> None:
    rows = ["# Exploratory equivalence check, C vs BP", "",
            "90% family-cluster bootstrap CI of C - BP (10,000 resamples, seed 99). Equivalence at margin d holds "
            "when the whole 90% CI lies inside (-d, +d) (two one-sided tests at alpha 0.05). The margin was not "
            "pre-registered: this is exploratory and only informs the margin of the next study. "
            "Script: `scripts/equivalence_check.py`.", "",
            "| study | model | families | C | BP | C - BP | 90% CI | smallest margin with equivalence | "
            "equivalent at 5 points? |", "|---|---|---|---|---|---|---|---|---|"]
    for st in ("main", "main-gemma", "heldout"):
        sc = family_scores(st)
        for m in sorted({k[0] for k in sc}):
            if (m, "C") not in sc or (m, "BP") not in sc:
                continue
            fams = sorted(set(sc[(m, "C")]) & set(sc[(m, "BP")]))
            x = np.array([sc[(m, "C")][f] for f in fams])
            y = np.array([sc[(m, "BP")][f] for f in fams])
            d, lo, hi = cluster_bootstrap_diff(x, y, B=10_000, seed=99, level=0.90)
            marg = max(abs(lo), abs(hi))
            rows.append(f"| {st} | {m} | {len(fams)} | {100 * x.mean():.1f}% | {100 * y.mean():.1f}% | "
                        f"{100 * d:+.1f} | [{100 * lo:+.1f}, {100 * hi:+.1f}] | {100 * marg:.1f} points | "
                        f"{'yes' if marg < 0.05 else 'no'} |")
    out = ROOT / "results" / "equivalence_check.md"
    out.write_text("\n".join(rows) + "\n", encoding="utf-8")
    sys.stdout.buffer.write(("\n".join(rows) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
