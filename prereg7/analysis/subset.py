"""Study 7: draw the 60 families (prereg7/analysis_plan.md). Run once before the freeze; writes prereg7/subset.txt.

A family is eligible if it is in VeriBench's main split and has at least one natural or mutant instance there.
"""
from __future__ import annotations

import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from prl.config import load_yaml  # noqa: E402
from prl.tasks import instances as INS  # noqa: E402

cfg = load_yaml(ROOT / "prereg7" / "study.yaml")["analysis"]["subset"]
fams = sorted({i.family_id for i in INS.load_all() if i.split == "main" and i.kind in ("natural", "mutant")})
pick = sorted(random.Random(int(cfg["seed"])).sample(fams, int(cfg["families"])))
(ROOT / "prereg7" / "subset.txt").write_text("\n".join(pick) + "\n", encoding="utf-8", newline="\n")
print(f"{len(fams)} eligible families; drew {len(pick)}")
