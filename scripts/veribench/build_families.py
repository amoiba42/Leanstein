"""Build and check VeriBench study families on IREL (Lean only, no model).

For every candidate task: convert (prl/tasks/veribench.py), then with the trusted judge
  ref   - reference code, portfolio mode, visible tests (condition T: does the frozen portfolio prove it?)
  gold  - reference code + VeriBench's own proofs (model-proof mode): the conversion is faithful if they still
          prove the locked theorem under Lean 4.24 (`proof_errors` empty; the axiom check is reported separately
          because gold proofs use native_decide).
Writes <out>/families/*.json, <out>/build.jsonl and <out>/summary.md. Resumable.

Usage: python build_families.py <veribench dir> <candidates.json> <out dir> [threads]
"""
from __future__ import annotations

import collections
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import os  # noqa: E402

root, cands_p, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
threads = int(sys.argv[4]) if len(sys.argv) > 4 else 8
os.environ.setdefault("PRL_LEAN_WORKERS", str(threads))
from prl.lean.verify import Judge  # noqa: E402
from prl.tasks import veribench as VB  # noqa: E402

(out / "families").mkdir(parents=True, exist_ok=True)
logp = out / "build.jsonl"
done = {json.loads(l)["task"] for l in open(logp)} if logp.exists() else set()
judge = Judge(use_cache=False)


def one(task: str) -> dict:
    src = (root / task / "solution" / "gold.lean").read_text(encoding="utf-8")
    desc = VB.description_from_instruction((root / task / "instruction.md").read_text(encoding="utf-8"))
    rec = {"task": task}
    try:
        fam = VB.build_family(task, src, desc)
    except VB.Skip as e:
        return {**rec, "converted": False, "skip": str(e)}
    rec.update(converted=True, family_id=fam.family_id, fn=fam.fn, n_tests=len(fam.visible_tests))
    ref = fam.ref_code
    vr = judge.verify(fam, {**ref, "proof_aux": "", "proof": ""}, "portfolio", skip_static=True, tests="visible")
    if vr.infra_error:
        vr = judge.verify(fam, {**ref, "proof_aux": "", "proof": ""}, "portfolio", skip_static=True, tests="visible")
    rec.update(compile_ok=vr.compile_ok, visible_pass=vr.visible_pass, n_visible_fail=vr.n_visible_fail,
               T_closed=bool(vr.success), T_entry=vr.closing_entry, ref_failure=vr.failure_kind,
               ref_errors=(vr.lean_errors or [])[:2], infra=vr.infra_error)
    try:
        g = VB.gold_proof(src, fam)
        gv = judge.verify(fam, {**ref, **g}, "model_proof", skip_static=True, tests="visible")
        # faithful = Lean accepts the gold proof of our locked theorem with no error (axioms reported apart:
        # gold proofs may use native_decide, which the study's judge does not allow)
        rec.update(gold_proof_ok=bool(gv.compile_ok and gv.visible_pass and not gv.proof_errors and not gv.lean_errors),
                   gold_judge_accepts=gv.model_proof_ok, gold_integrity=gv.integrity_reasons,
                   gold_failure=gv.failure_kind, gold_errors=(gv.proof_errors or gv.lean_errors or [])[:2])
    except Exception as e:  # noqa: BLE001
        rec.update(gold_proof_ok=False, gold_failure=f"exception:{type(e).__name__}", gold_errors=[str(e)[:200]])
    d = fam.to_json()
    d["ref"] = {"compiles": vr.compile_ok, "visible_pass": vr.visible_pass,
                "T": {"closed": bool(vr.success), "entry": vr.closing_entry}, "gold_proof_ok": rec["gold_proof_ok"]}
    d["eligible"] = bool(vr.compile_ok and vr.visible_pass)
    d["exclusion_reason"] = None if d["eligible"] else f"reference:{vr.failure_kind}"
    (out / "families" / f"{fam.family_id}.json").write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8")
    return rec


todo = [t for t in json.load(open(cands_p)) if t not in done]
with open(logp, "a", encoding="utf-8") as fh, ThreadPoolExecutor(threads) as ex:
    for r in ex.map(one, todo):
        fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        fh.flush()

rows = [json.loads(l) for l in open(logp, encoding="utf-8")]
conv = [r for r in rows if r["converted"]]
elig = [r for r in conv if r.get("compile_ok") and r.get("visible_pass")]
lines = ["# VeriBench conversion and screening (IREL, Lean 4.24.0 + Mathlib, trusted judge)", "",
         f"- candidates (Pre, Post_prop, correctness_thm present; no `sorry` outside comments): {len(rows)}",
         f"- converted: {len(conv)}; skipped: {len(rows) - len(conv)}",
         f"- reference compiles: {sum(bool(r.get('compile_ok')) for r in conv)}",
         f"- reference passes all visible tests (eligible): {len(elig)}",
         f"- gold proofs still prove the converted theorem (faithfulness): "
         f"{sum(bool(r.get('gold_proof_ok')) for r in elig)} of {len(elig)} eligible",
         f"- condition T (frozen portfolio proves the reference): {sum(r['T_closed'] for r in elig)} of {len(elig)} "
         f"eligible ({(100 * sum(r['T_closed'] for r in elig) / max(1, len(elig))):.1f}%)", "",
         "Skip reasons: " + json.dumps(collections.Counter(r.get("skip", "") for r in rows if not r["converted"]).most_common()),
         "", "| set | eligible | T closed | gold proof ok |", "|---|---|---|---|"]
by = collections.defaultdict(list)
for r in elig:
    by[r["task"].split("__")[0].replace("_real", "").replace("_synthetic", "")].append(r)
for k in sorted(by):
    v = by[k]
    lines.append(f"| {k} | {len(v)} | {sum(x['T_closed'] for x in v)} | {sum(bool(x.get('gold_proof_ok')) for x in v)} |")
(out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
