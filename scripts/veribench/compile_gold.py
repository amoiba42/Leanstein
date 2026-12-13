"""Compile VeriBench gold files under the study's pinned Lean 4.24 + Mathlib (read-only use of lean_env).
Usage: python compile_gold.py <veribench dir> <task list json or 'all'> <out.jsonl> [workers]
Records exit code, wall time, whether Lean reported `sorry`, and the first error lines."""
import json, os, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from prl.config import lean_env  # noqa: E402

root, sel, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
workers = int(sys.argv[4]) if len(sys.argv) > 4 else 16
tasks = sorted(p.name for p in root.iterdir() if p.is_dir()) if sel == "all" else json.load(open(sel))
done = {json.loads(l)["task"] for l in open(out)} if out.exists() else set()
le = lean_env()
tmp = Path(tempfile.mkdtemp(prefix="vbgold_"))


def one(t):
    src = (root / t / "solution" / "gold.lean").read_text(encoding="utf-8")
    f = tmp / f"{t}.lean"
    f.write_text(src, encoding="utf-8")
    t0 = time.time()
    try:
        p = subprocess.run([le.lean_exe, str(f)], env=le.env(), capture_output=True, text=True, timeout=600)
        rc, txt = p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        rc, txt = -9, "TIMEOUT"
    errs = [l for l in txt.splitlines() if ": error" in l or l == "TIMEOUT"]
    return {"task": t, "rc": rc, "secs": round(time.time() - t0, 1), "sorry_warning": "declaration uses 'sorry'" in txt,
            "n_errors": len(errs), "first_errors": errs[:3]}


with open(out, "a") as fh, ThreadPoolExecutor(workers) as ex:
    for r in ex.map(one, [t for t in tasks if t not in done]):
        fh.write(json.dumps(r) + "\n"); fh.flush()
rows = [json.loads(l) for l in open(out)]
ok = [r for r in rows if r["rc"] == 0 and not r["sorry_warning"]]
print(f"compiled {len(rows)}: clean {len(ok)}, errors {sum(r['rc'] != 0 for r in rows)}, "
      f"sorry-warnings {sum(r['sorry_warning'] for r in rows)}")
