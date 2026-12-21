"""Study 6, step 2: one natural-bug instance per main family (prereg6/analysis_plan.md). Mechanical; frozen.

Run after `prl bugs natural` and before any study 6 run, with PRL_PREREG set to this folder. For every main-split
family with at least one study 6 natural instance, one instance is drawn uniformly with random.Random(f"{seed}:{fid}")
from that family's instances sorted by id; the drawn instance keeps split "main", the others get split "unselected"
(kept on disk, never run). Writes results/study6_<bench>/selection.csv and selection.md.
"""
from __future__ import annotations

import csv
import random
from collections import defaultdict

from common import BENCH, CFG, ROOT

from prl.config import PATHS, read_json
from prl.tasks import instances as INS


def main() -> int:
    seed = int(CFG["bugs"]["selection_seed"])
    gens = set(CFG["models"]["natural_generators"])
    main_fams = set(read_json(PATHS.data / "splits.json")["main"])
    by_fam: dict[str, list] = defaultdict(list)
    for i in INS.load_all(kind="natural"):
        if i.family_id in main_fams and i.provenance.get("generator") in gens:
            by_fam[i.family_id].append(i)
    out = ROOT / "results" / f"study6_{BENCH}"
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for fid in sorted(by_fam):
        cands = sorted(by_fam[fid], key=lambda x: x.instance_id)
        pick = random.Random(f"{seed}:{fid}").choice(cands)
        for c in cands:
            c.split = "main" if c is pick else "unselected"
            INS.save(c)
        rows.append({"family_id": fid, "candidates": len(cands), "selected": pick.instance_id,
                     "generator": pick.provenance.get("generator"), "weak_spec": bool(pick.start_T.get("weak_spec"))})
    with open(out / "selection.csv", "w", newline="\n", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["family_id"])
        w.writeheader()
        w.writerows(rows)
    gcount: dict[str, int] = defaultdict(int)
    for r in rows:
        gcount[r["generator"]] += 1
    md = [f"# Study 6 natural-bug selection ({BENCH})", "",
          f"Main families: {len(main_fams)}; with at least one study 6 natural bug: {len(rows)} "
          f"(threshold for confirmatory tests: {CFG['bugs']['min_natural_families']}).",
          f"Candidates in total: {sum(r['candidates'] for r in rows)}; selection seed {seed}.", "",
          "| generator of the selected instance | families |", "|---|---|"]
    md += [f"| {g} | {n} |" for g, n in sorted(gcount.items())]
    (out / "selection.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
