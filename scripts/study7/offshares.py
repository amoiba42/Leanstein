"""Study 7 secondary: model-proved share and success counts with reasoning off (study 3 / study 5 seed-11 runs)
on the 60 study 7 families, next to the reasoning-on cells. Run from /data/inesh_pig7/code with the Leanstein venv."""
import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, ".")
from prl.analysis.report import load_runs
S3 = Path(sys.argv[1]); S5 = Path(sys.argv[2])
fams = set(Path("prereg7/subset.txt").read_text().split())
sets = {"qwen3.5-4b": (["s3-main-4b"], ["s5-4b-s11"]), "qwen3.5-9b": (["s3-main-9b-a", "s3-main-9b-b"], ["s5-9b-s11"])}
rows = []
for m, (a, b) in sets.items():
    off = pd.concat([load_runs([S3 / d for d in a]), load_runs([S5 / d for d in b])], ignore_index=True)
    off = off[(off.split == "main") & (off.model == m) & (off.seed == 11) & off.family_id.isin(fams)
              & off.condition.isin(["Cf", "Pf", "K"])]
    for c, g in off.groupby("condition"):
        s = g[g.success]
        rows.append({"model": m, "condition": c, "runs": len(g), "successes": len(s),
                     "proved_by_model": int((s.proof_source == "model").sum())})
print(pd.DataFrame(rows).to_csv(index=False))
