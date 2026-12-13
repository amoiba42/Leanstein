"""Apply study 3's pre-registered bug-pool rule (prereg3/study.yaml `bugs`) after the splits, before any run:
natural bugs if they cover at least `min_natural_families` families of `main`, otherwise natural ∪ mutant.
Writes results/study3/pool_decision.json and prints the kinds (comma-separated) on the last line."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from prl.config import PATHS, ensure_dir, study_config  # noqa: E402
from prl.tasks import instances as INS  # noqa: E402

cfg = study_config()["bugs"]
ins = [i for i in INS.load_all() if i.split == "main"]
nat = {i.family_id for i in ins if i.kind == "natural"}
mut = {i.family_id for i in ins if i.kind == "mutant"}
use_nat = len(nat) >= int(cfg["min_natural_families"])
kinds = ["natural"] if use_nat else ["mutant", "natural"]
fam_pool = nat if use_nat else nat | mut
d = {"rule": f"natural if natural bugs cover >= {cfg['min_natural_families']} main families, else natural+mutant",
     "main_families_with_natural": len(nat), "main_families_with_mutant": len(mut),
     "main_instances_natural": sum(i.kind == "natural" for i in ins),
     "main_instances_mutant": sum(i.kind == "mutant" for i in ins),
     "pool": "+".join(kinds), "n_main_families_in_pool": len(fam_pool)}
out = ensure_dir(PATHS.results / "study3")
(out / "pool_decision.json").write_text(json.dumps(d, indent=1), encoding="utf-8")
print(json.dumps(d))
print(d["n_main_families_in_pool"])
print(",".join(kinds))
