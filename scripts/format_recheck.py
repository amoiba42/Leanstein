"""Format-loss re-check: how much of B's and BP's deficit is a rejected `import` line? (post-hoc, no model calls)

The static scan rejects any `import` command (prereg rule, ADR 0007). Qwen models often start their helper block
with `import Mathlib`, which is harmless here because the harness already imports Mathlib. This script takes every
logged attempt whose ONLY integrity reasons are `import` commands, deletes the `import` lines, and gives the
answer again to the trusted judge in the condition's mode (cache off). Every other check is unchanged.

A run is then counted as "forgiven success" if it succeeded in the log, or if any of its import-only attempts
passes after the lines are removed. This is an UPPER bound for the forgiven condition: a real run that had accepted
that attempt would have stopped there, and the later attempts would have differed. It is exploratory and is not
part of the frozen analysis; it is reported as a sensitivity check.

    uv run python scripts/format_recheck.py [--studies main,main-gemma,heldout] [--threads 4]
    uv run python scripts/format_recheck.py --summary

Resumable: results go to results/format_recheck/recheck.jsonl; attempts already there are skipped.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import threading
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from reverify import _lines  # noqa: E402

STUDIES = ["main", "main-gemma", "heldout"]
FIELDS = ("code_aux", "code", "proof_aux", "proof")
_IMPORT_LINE = re.compile(r"(?m)^[ \t]*import[ \t]+[^\n]*\n?")


def import_only(a: dict) -> bool:
    v = a.get("verify") or {}
    rs = v.get("integrity_reasons") or []
    return a.get("failure_kind") == "integrity" and bool(rs) and all(r.endswith(":command:import") for r in rs)


def strip_imports(cand: dict) -> dict:
    return {k: _IMPORT_LINE.sub("", cand.get(k) or "") for k in FIELDS}


def key(a: dict) -> str:
    return f'{a["study_id"]}|{a["run_id"]}|{a["attempt_idx"]}'


def family_rates(runs: list[dict], ok_field: str) -> dict:
    """Family score as in the frozen analysis: share of families with any solved instance, mean over seeds."""
    per = defaultdict(lambda: defaultdict(bool))  # (study, model, cond, seed) -> family -> solved
    for r in runs:
        k = (r["study_id"], r["model"], r["condition"], r["seed"])
        per[k][r["family_id"]] |= bool(r[ok_field])
    agg = defaultdict(list)
    for (st, m, c, _s), fams in per.items():
        agg[(st, m, c)].append(sum(fams.values()) / len(fams))
    return {k: (sum(v) / len(v), len(v)) for k, v in agg.items()}


def summarize(out: Path, studies: list[str]) -> None:
    rec = {f'{r["study"]}|{r["run_id"]}|{r["attempt_idx"]}': r for r in _lines(out / "recheck.jsonl")}
    runs = []
    for st in studies:
        rescued = defaultdict(bool)
        for r in rec.values():
            if r["study"] == st and r["re_success"]:
                rescued[r["run_id"]] = True
        for r in _lines(ROOT / "runs" / st / "runs.jsonl"):
            r = dict(r, study_id=st)
            r["forgiven"] = bool(r["success"]) or rescued[r["run_id"]]
            runs.append(r)
    logged = family_rates(runs, "success")
    forgiven = family_rates(runs, "forgiven")
    n_att = defaultdict(int)
    n_ok = defaultdict(int)
    for r in rec.values():
        k = (r["study"], r["model"], r["condition"])
        n_att[k] += 1
        n_ok[k] += bool(r["re_success"])
    rescued_runs = defaultdict(int)
    for r in runs:
        if r["forgiven"] and not r["success"]:
            rescued_runs[(r["study_id"], r["model"], r["condition"])] += 1
    L = ["# Format-loss re-check (exploratory, post-hoc)", "",
         "Every logged attempt rejected ONLY for `import` lines was re-verified with those lines deleted "
         "(trusted judge, condition's mode, cache off, all other checks unchanged). A run counts as a forgiven "
         "success if it succeeded in the log or any such attempt now passes. The forgiven rate is an upper bound: "
         "an accepted attempt would have ended the run. Script: `scripts/format_recheck.py`.", "",
         "| study | model | condition | import-only attempts | pass after deleting imports | runs rescued | "
         "family rate, logged | family rate, forgiven (upper bound) |",
         "|---|---|---|---|---|---|---|---|"]
    for k in sorted(logged):
        lr, ns = logged[k]
        fr, _ = forgiven[k]
        L.append(f"| {k[0]} | {k[1]} | {k[2]} | {n_att.get(k, 0)} | {n_ok.get(k, 0)} | {rescued_runs.get(k, 0)} | "
                 f"{100 * lr:.1f}% | {100 * fr:.1f}% |")
    L += ["", "## C minus forgiven control (family-rate points)", "",
          "| study | model | C | B logged → forgiven | C − B logged → forgiven | BP logged → forgiven | "
          "C − BP logged → forgiven |", "|---|---|---|---|---|---|---|"]
    for st in studies:
        for m in sorted({k[1] for k in logged if k[0] == st}):
            if (st, m, "C") not in logged:
                continue
            c = 100 * forgiven[(st, m, "C")][0]
            row = [st, m, f"{c:.1f}%"]
            for x in ("B", "BP"):
                if (st, m, x) in logged:
                    lo, fo = 100 * logged[(st, m, x)][0], 100 * forgiven[(st, m, x)][0]
                    row += [f"{lo:.1f}% → {fo:.1f}%", f"{c - lo:+.1f} → {c - fo:+.1f}"]
                else:
                    row += ["", ""]
            L.append("| " + " | ".join(row) + " |")
    (out / "summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    sys.stdout.buffer.write(("\n".join(L) + "\n").encode("utf-8"))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--studies", default=",".join(STUDIES))
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--out", default="results/format_recheck")
    ap.add_argument("--summary", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    studies = a.studies.split(",")
    out = ROOT / a.out
    out.mkdir(parents=True, exist_ok=True)
    if a.summary:
        summarize(out, studies)
        return
    os.environ.setdefault("PRL_LEAN_WORKERS", str(a.threads))
    from prl.conditions.protocols import MODE
    from prl.config import PATHS, read_json
    from prl.lean import runner
    from prl.lean.verify import Judge
    from prl.tasks.verina import Family

    done = {f'{r["study"]}|{r["run_id"]}|{r["attempt_idx"]}' for r in _lines(out / "recheck.jsonl")}
    todo = []
    for st in studies:
        n = 0
        for at in _lines(ROOT / "runs" / st / "attempts.jsonl"):
            if import_only(at):
                n += 1
                if key(at) not in done:
                    todo.append(at)
        print(f"{st}: {n} import-only attempts", flush=True)
    if a.limit:
        todo = todo[:a.limit]
    print(f"to verify: {len(todo)}", flush=True)
    judge = Judge(use_cache=False)
    fams: dict = {}
    lock = threading.Lock()

    def fam(fid: str):
        with lock:
            if fid not in fams:
                fams[fid] = Family.from_json(read_json(PATHS.families / f"{fid}.json"))
            return fams[fid]

    def one(at: dict) -> dict:
        cand = strip_imports(at)
        vr = judge.verify(fam(at["family_id"]), cand, MODE[at["condition"]])
        if vr.infra_error:
            vr = judge.verify(fam(at["family_id"]), cand, MODE[at["condition"]])
        return {"study": at["study_id"], "run_id": at["run_id"], "attempt_idx": at["attempt_idx"],
                "model": at["model"], "condition": at["condition"], "family_id": at["family_id"],
                "instance_id": at["instance_id"], "seed": at["seed"], "re_success": vr.success,
                "failure_kind": vr.failure_kind, "proof_source": vr.proof_source,
                "closing_entry": vr.closing_entry, "integrity_reasons": vr.integrity_reasons,
                "infra_error": vr.infra_error, "lean_s": round(vr.lean_s, 2)}

    fh = open(out / "recheck.jsonl", "a", encoding="utf-8")
    t0 = time.time()
    n = ok = 0
    try:
        with ThreadPoolExecutor(a.threads) as ex:
            for f in as_completed([ex.submit(one, at) for at in todo]):
                rec = f.result()
                n += 1
                ok += bool(rec["re_success"])
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                fh.flush()
                if n % 100 == 0 or n == len(todo):
                    el = time.time() - t0
                    print(f"{n}/{len(todo)}, {ok} pass, {el / 60:.1f} min, eta {el / n * (len(todo) - n) / 60:.0f} min",
                          flush=True)
    finally:
        fh.close()
        runner.shutdown()
    summarize(out, studies)


if __name__ == "__main__":
    main()
