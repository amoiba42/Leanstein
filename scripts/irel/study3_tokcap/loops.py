"""Completion-cap re-run: do the completions cut at 4,096 tokens end in a repetition loop? Run on the server from the
re-run folder (needs runs/*/raw/). A cut completion counts as a loop if its last 1,500 characters compress (zlib) to
under 12% of their size. Output: results/study3_tokcap/loops.txt"""
import json, glob, zlib, collections, os
# cut calls in the s3tok cells: is the tail a repetition loop?
cut = {}
for f in glob.glob("runs/s3tok-4b-s*/attempts.jsonl"):
    d = os.path.dirname(f)
    for l in open(f):
        t = json.loads(l)
        if t.get("finish_reason") == "length":
            cut[(d, t["run_id"], t["attempt_idx"])] = t["condition"]
res = collections.Counter(); tot = collections.Counter(); ex = {}
def loop(s):
    tail = s[-1500:]
    if len(tail) < 500: return False
    # compression ratio of the tail: repeated text compresses far better than code or prose
    r = len(zlib.compress(tail.encode())) / len(tail.encode())
    return r < 0.12
ratios = collections.defaultdict(list)
for (d, rid, a), cond in cut.items():
    p = glob.glob(f"{d}/raw/*/{rid}_{a}.json")
    if not p: continue
    out = json.load(open(p[0]))["output"] or ""
    tot[cond] += 1
    tail = out[-1500:].encode()
    r = len(zlib.compress(tail)) / max(len(tail), 1); ratios[cond].append(r)
    if loop(out): res[cond] += 1; ex.setdefault(cond, out[-300:])
for c in sorted(tot):
    v = sorted(ratios[c]); print(c, "cut", tot[c], "loop-like", res[c], f"{100*res[c]/tot[c]:.1f}%", "median tail ratio", round(v[len(v)//2], 3))
for c, e in ex.items(): print("==", c, repr(e[-200:]))
