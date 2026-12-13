"""Portfolio probe: how many already-logged, test-passing but unproved programs would a candidate portfolio prove?

No model is called. The pool is every distinct program (family, helper code, code) that passed all visible and
hidden tests in a logged attempt but was not proved by the frozen study 1 portfolio (failure kind `proof` in
conditions C, Cplain, S, Splain, BP), plus, with --references, the reference implementation of every eligible
family in the chosen splits. Each program is given to the trusted judge in `portfolio` mode with the candidate
portfolio file (cache on; the cache key includes the portfolio hash).

Development pool for a new portfolio: pilot and held-out logs. The `main` logs are kept for the exploratory test,
because study 2a reuses the main families.

    python scripts/portfolio_probe.py --portfolio prereg2/portfolio.yaml --studies pilot,heldout --tag dev
    python scripts/portfolio_probe.py --summary --tag dev

Resumable: results go to results/portfolio_probe/<tag>.jsonl.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import threading
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from reverify import _lines  # noqa: E402

PROOF_FAIL_CONDS = {"C", "Cplain", "S", "Splain", "BP"}


def pool(studies: list[str], references: bool) -> list[dict]:
    seen: dict[str, dict] = {}
    for st in studies:
        for a in _lines(ROOT / "runs" / st / "attempts.jsonl"):
            if a.get("failure_kind") != "proof" or a.get("condition") not in PROOF_FAIL_CONDS:
                continue
            cand = {"code_aux": a.get("code_aux") or "", "code": a.get("code") or "", "proof_aux": "", "proof": ""}
            k = hashlib.sha256(json.dumps([a["family_id"], cand["code_aux"], cand["code"]]).encode()).hexdigest()[:16]
            if k not in seen:
                seen[k] = {"key": k, "family_id": a["family_id"], "source": f"{st}:{a['condition']}", "cand": cand}
    if references:
        from prl.config import PATHS, read_json
        from prl.tasks.verina import Family
        splits = read_json(PATHS.data / "splits.json")
        for st in studies:
            sp = {"pilot": "pilot", "heldout": "heldout", "main": "main"}.get(st)
            for fid in (splits.get(sp, []) if sp else []):
                f = Family.from_json(read_json(PATHS.families / f"{fid}.json"))
                if not f.eligible:
                    continue
                cand = {**f.ref_code, "proof_aux": "", "proof": ""}
                k = "ref:" + fid
                seen.setdefault(k, {"key": k, "family_id": fid, "source": f"{st}:reference", "cand": cand})
    return list(seen.values())


def summarize(out: Path) -> None:
    rows = list(_lines(out))
    by_src = defaultdict(lambda: [0, 0])
    entries = Counter()
    for r in rows:
        kind = "reference" if r["source"].endswith(":reference") else "logged program"
        by_src[(r["source"].split(":")[0], kind)][0] += 1
        by_src[(r["source"].split(":")[0], kind)][1] += bool(r["proved"])
        if r["proved"]:
            entries[(r["closing_entry"] or "").split("@")[0]] += 1
    L = [f"# Portfolio probe: {out.stem}", "", f"Portfolio file: `{rows[0]['portfolio'] if rows else ''}` "
         f"(sha256 {rows[0]['portfolio_sha'][:12] if rows else ''}).", "",
         "| study | programs | n | proved |", "|---|---|---|---|"]
    for (st, kind), (n, ok) in sorted(by_src.items()):
        L.append(f"| {st} | {kind} | {n} | {ok} ({100 * ok / max(n, 1):.1f}%) |")
    L += ["", "Closing entries (first entry, in order, that closes the theorem):", ""]
    L += [f"- `{e}`: {n}" for e, n in entries.most_common()]
    text = "\n".join(L) + "\n"
    out.with_suffix(".md").write_text(text, encoding="utf-8")
    sys.stdout.buffer.write(text.encode("utf-8"))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--portfolio", default="prereg/portfolio.yaml")
    ap.add_argument("--studies", default="pilot,heldout")
    ap.add_argument("--references", action="store_true")
    ap.add_argument("--tag", required=True)
    ap.add_argument("--threads", type=int, default=8)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--summary", action="store_true")
    a = ap.parse_args()
    out = ROOT / "results" / "portfolio_probe" / f"{a.tag}.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    if a.summary:
        summarize(out)
        return
    os.environ.setdefault("PRL_LEAN_WORKERS", str(a.threads))
    from prl.config import PATHS, read_json
    from prl.lean import runner
    from prl.lean.portfolio import load_portfolio
    from prl.lean.verify import Judge
    from prl.tasks.verina import Family

    pf_path = str((ROOT / a.portfolio).resolve())
    judge = Judge(use_cache=True)
    judge.pf = load_portfolio(pf_path)
    done = {r["key"] for r in _lines(out)}
    todo = [p for p in pool(a.studies.split(","), a.references) if p["key"] not in done]
    if a.limit:
        todo = todo[:a.limit]
    print(f"to probe: {len(todo)} programs with {a.portfolio}", flush=True)
    fams: dict = {}
    lock = threading.Lock()

    def fam(fid: str):
        with lock:
            if fid not in fams:
                fams[fid] = Family.from_json(read_json(PATHS.families / f"{fid}.json"))
            return fams[fid]

    def one(p: dict) -> dict:
        f = fam(p["family_id"])
        vr = judge.verify(f, p["cand"], "portfolio", skip_static=p["source"].endswith(":reference"))
        if vr.infra_error:
            vr = judge.verify(f, p["cand"], "portfolio", skip_static=p["source"].endswith(":reference"))
        return {"key": p["key"], "family_id": p["family_id"], "source": p["source"], "portfolio": a.portfolio,
                "portfolio_sha": judge.pf.sha256, "proved": bool(vr.success), "failure_kind": vr.failure_kind,
                "closing_entry": vr.closing_entry, "infra_error": vr.infra_error, "lean_s": round(vr.lean_s, 2)}

    t0 = time.time()
    n = ok = 0
    with open(out, "a", encoding="utf-8") as fh:
        try:
            with ThreadPoolExecutor(a.threads) as ex:
                for fut in as_completed([ex.submit(one, p) for p in todo]):
                    r = fut.result()
                    n += 1
                    ok += r["proved"]
                    fh.write(json.dumps(r) + "\n")
                    fh.flush()
                    if n % 25 == 0 or n == len(todo):
                        el = time.time() - t0
                        print(f"{n}/{len(todo)}, {ok} proved, {el / 60:.1f} min", flush=True)
        finally:
            runner.shutdown()
    summarize(out)


if __name__ == "__main__":
    main()
