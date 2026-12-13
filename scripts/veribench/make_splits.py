"""Family-level splits for VeriBench families (study 3). VERINA's `make_splits` stratifies by its basic/advanced
tiers, which VeriBench does not have; here the pilot is drawn proportionally from each VeriBench set (the family's
`tier` is its set, e.g. `aerospace_set_real`), with the same seed and the same held-out rule. Pure function of the
sorted eligible family ids and the seed, so it is reproducible.

Usage (PRL_PREREG=prereg3, from the study 3 code folder): python scripts/veribench/make_splits.py
"""
from __future__ import annotations

import math
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


def make_splits_by_set(fams, pilot_n: int, heldout_frac: float, seed: int) -> dict[str, list[str]]:
    elig = sorted((f for f in fams if f.eligible), key=lambda f: f.family_id)
    by = defaultdict(list)
    for f in elig:
        by[f.tier].append(f.family_id)
    rng = random.Random(seed)
    sets = sorted(by)
    for s in sets:
        rng.shuffle(by[s])
    # largest-remainder allocation of the pilot over the sets (ties broken by set name)
    n = len(elig)
    quota = {s: pilot_n * len(by[s]) / n for s in sets}
    alloc = {s: math.floor(q) for s, q in quota.items()}
    for s in sorted(sets, key=lambda s: (-(quota[s] - alloc[s]), s))[: pilot_n - sum(alloc.values())]:
        alloc[s] += 1
    pilot = sorted(x for s in sets for x in by[s][: alloc[s]])
    main = sorted(x for s in sets for x in by[s][alloc[s]:])
    rng2 = random.Random(seed + 1)
    m2 = list(main)
    rng2.shuffle(m2)
    held = sorted(m2[: math.ceil(heldout_frac * len(main))])
    return {"pilot": pilot, "main": sorted(set(main) - set(held)), "heldout": held, "seed": [seed]}


if __name__ == "__main__":
    from prl.config import study_config
    from prl.tasks import splits as SP
    from prl.tasks import verina as V
    cfg = study_config()["splits"]
    sp = make_splits_by_set(V.all_saved(), int(cfg["pilot_n"]), float(cfg["heldout_frac"]), int(cfg["seed"]))
    counts = SP.apply_splits(sp)
    print({k: len(v) for k, v in sp.items() if k != "seed"}, "instances:", counts)
