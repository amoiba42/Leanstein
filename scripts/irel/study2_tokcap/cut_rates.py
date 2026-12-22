# Usage (on the server, from the re-run folder): python scripts/irel/study2_tokcap/cut_rates.py
# Per 2x2 cell of Qwen3.5-4B: model calls, calls cut at the completion cap (finish_reason "length"), their lengths;
# for the completion-cap re-run (s2tok, cap 4096) and the no-time-cap re-run it is compared with (s2nt, cap 1536).
import json, glob, collections
for pat in ["runs/s2tok-4b-s*", "/scratch/inesh/pig_s2nt/runs/s2nt-4b-s*"]:
    cuts = collections.defaultdict(list); mx = collections.Counter(); over = collections.Counter(); calls = collections.Counter()
    for f in sorted(glob.glob(pat + "/attempts.jsonl")):
        for l in open(f):
            t = json.loads(l)
            if t.get("model") != "qwen3.5-4b": continue
            c = t["condition"]; o = t.get("tokens_out") or 0; calls[c] += 1
            mx[c] = max(mx[c], o); over[c] += o > 1536
            if t.get("finish_reason") == "length": cuts[c].append(o)
    print(pat)
    for c in sorted(calls):
        v = sorted(cuts[c]); med = v[len(v)//2] if v else None
        print(f"  {c}: calls {calls[c]} max_out {mx[c]} calls_out>1536 {over[c]} ({100*over[c]/calls[c]:.2f}%) cut {len(v)} min/med/max cut out {v[0] if v else None}/{med}/{v[-1] if v else None}")
