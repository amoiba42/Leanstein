"""Study 6 secondary (prereg6/analysis_plan.md): K's switch rate and the split of its successes between phases.
Per (benchmark, model): K runs, runs that switched (any call in phase Pf), successes in the code phase and after the
switch, and after-switch successes whose proof the model wrote. Reads runs/<job>/{runs,attempts}.jsonl[.gz].
Usage: python scripts/study6/cascade_phases.py <runs_root> [<runs_root> ...]  (prints CSV)"""
import gzip
import json
import sys
from collections import defaultdict
from pathlib import Path


def lines(p):
    op = gzip.open if p.suffix == ".gz" else open
    with op(p, "rt", encoding="utf-8") as f:
        for ln in f:
            if ln.strip():
                yield json.loads(ln)


def ap(d):
    return d / "attempts.jsonl.gz" if (d / "attempts.jsonl.gz").exists() else d / "attempts.jsonl"


agg = defaultdict(lambda: defaultdict(int))
for root in map(Path, sys.argv[1:]):
    for d in sorted(root.glob("s6-*")):
        runs = {r["run_id"]: r for r in lines(d / "runs.jsonl") if r["condition"] == "K" and r.get("split") == "main"}
        sw, succ_phase = set(), {}
        for t in lines(ap(d)):
            if t["condition"] != "K" or t["run_id"] not in runs:
                continue
            if t.get("phase") == "Pf":
                sw.add(t["run_id"])
            if t.get("success") and t["run_id"] not in succ_phase:
                succ_phase[t["run_id"]] = t.get("phase")
        bench = d.name.split("-")[1]
        for rid, r in runs.items():
            a = agg[(bench, r["model"])]
            a["runs"] += 1
            a["switched"] += rid in sw
            if r["success"]:
                a["successes"] += 1
                ph = succ_phase.get(rid)
                a["succ_code_phase"] += ph == "Cf"
                a["succ_after_switch"] += ph == "Pf"
                a["succ_after_switch_model_proof"] += ph == "Pf" and r.get("proof_source") == "model"
cols = ["runs", "switched", "successes", "succ_code_phase", "succ_after_switch", "succ_after_switch_model_proof"]
print("benchmark,model," + ",".join(cols))
for (b, m), a in sorted(agg.items()):
    print(f"{b},{m}," + ",".join(str(a[c]) for c in cols))
