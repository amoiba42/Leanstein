"""Textual survey of VeriBench gold files (no Lean). Usage: python survey.py <veribench_v1_3 dir> <out.json>"""
import collections, json, re, sys
from pathlib import Path

root, out = Path(sys.argv[1]), Path(sys.argv[2])
rows = []
for d in sorted(p for p in root.iterdir() if p.is_dir()):
    g = d / "solution" / "gold.lean"
    if not g.exists():
        rows.append({"task": d.name, "has_gold": False}); continue
    s = g.read_text(encoding="utf-8", errors="replace")
    imports = re.findall(r"(?m)^import\s+(\S+)", s)
    rows.append({
        "task": d.name, "set": d.name.split("__")[0], "has_gold": True, "lines": s.count("\n") + 1,
        "imports": imports,
        "has_pre": bool(re.search(r"(?m)^def\s+Pre\b", s)),
        "has_post": bool(re.search(r"(?m)^def\s+Post_prop\b", s)),
        "has_correctness": bool(re.search(r"(?m)^theorem\s+correctness_thm\b", s)),
        "n_examples": len(re.findall(r"(?m)^example\s*:", s)),
        "n_prop_defs": len(re.findall(r"(?m)^def\s+\w+_prop\b", s)),
        "native_decide": s.count("native_decide"),
        "has_namespace": bool(re.search(r"(?m)^namespace\s+\w+", s)),
        "sorry": len(re.findall(r"\bsorry\b", s)),
        "partial_or_unsafe": bool(re.search(r"\b(partial|unsafe)\s+def\b", s)),
    })
out.write_text(json.dumps(rows, indent=1), encoding="utf-8")
ok = [r for r in rows if r.get("has_gold")]
std = [r for r in ok if r["has_pre"] and r["has_post"] and r["has_correctness"]]
print("tasks", len(rows), "with gold", len(ok), "with Pre+Post_prop+correctness_thm", len(std))
print("imports", collections.Counter(tuple(r["imports"]) for r in ok).most_common(6))
print("sorry in gold", sum(r["sorry"] > 0 for r in ok), "partial/unsafe defs", sum(r["partial_or_unsafe"] for r in ok))
print("standard tasks by set:", dict(collections.Counter(r["set"] for r in std)))
print("examples per standard task: min/median/max",
      min(r["n_examples"] for r in std), sorted(r["n_examples"] for r in std)[len(std)//2], max(r["n_examples"] for r in std))
