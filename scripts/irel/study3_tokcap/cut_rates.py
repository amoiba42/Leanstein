# Usage (on the server, from /data/inesh_s3tok): python cut_rates.py
# Per cell of Qwen3.5-4B on VeriBench: model calls, calls cut at the completion cap (finish_reason "length");
# for the completion-cap re-run (s3tok, cap 4096) and study 3's main 4B runs (cap 1536).
import json, glob, collections
for pat in ["runs/s3tok-4b-s*", "/scratch/inesh/pig_vb/code/runs/s3-main-4b"]:
    cuts = collections.Counter(); over = collections.Counter(); calls = collections.Counter()
    for f in sorted(glob.glob(pat + "/attempts.jsonl")):
        for l in open(f):
            t = json.loads(l)
            if t.get("model") != "qwen3.5-4b": continue
            c = t["condition"]
            if c not in ("Cn", "Cf", "Pn", "Pf"): continue
            o = t.get("tokens_out") or 0; calls[c] += 1; over[c] += o > 1536
            if t.get("finish_reason") == "length": cuts[c] += 1
    print(pat)
    for c in sorted(calls):
        print(f"  {c}: calls {calls[c]} calls_out>1536 {over[c]} ({100*over[c]/calls[c]:.2f}%) cut {cuts[c]} ({100*cuts[c]/calls[c]:.2f}%)")
