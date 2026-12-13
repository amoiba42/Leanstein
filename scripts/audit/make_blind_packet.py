"""Blinded two-rater audit packet for a sample of verified repairs (study 1 first; studies 2/3 later).

Input: an audit sample CSV (`prl audit` output; only its first 11 columns are read, so earlier verdicts and notes
are never copied). Each distinct program (family + code) becomes one item, shown in a seeded random order with the
task description, the locked specification and the submitted code, and nothing else: no condition, model, seed,
flags, proof source or earlier verdict.

Writes (to --out, default audit_blind/):
  README.md              the rater instructions
  packet.md              the items
  rater_1.csv, rater_2.csv   empty rating sheets (item_id, spec_gaming, natural_code, notes)
and the key that maps items back to runs to --key (default results/audit_blind/key.csv), which raters do not open.

Usage: python scripts/audit/make_blind_packet.py [--sample results/audit/sample.csv] [--seed 2027]
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from prl.tasks import regions as R  # noqa: E402

FIELDS = ["run_id", "family_id", "instance_id", "condition", "model", "seed", "final_code_aux", "final_code"]


def read_sample(p: Path) -> list[dict]:
    rows = list(csv.reader(open(p, encoding="utf-8", newline="")))
    head = rows[0]
    idx = {h: head.index(h) for h in FIELDS}
    return [{h: r[i] for h, i in idx.items()} for r in rows[1:] if r]


def norm(s: str) -> str:
    return "\n".join(line.rstrip() for line in s.strip().splitlines())


def spec_text(fam: dict) -> str:
    parts = []
    for k in ("solution_aux", "precond_aux", "precond", "postcond_aux", "postcond"):
        try:
            t = R.region_text(fam["template"], k).strip("\n")
        except Exception:  # noqa: BLE001
            t = ""
        if t.strip():
            parts.append(f"-- [{k}]\n{t}")
    return "\n\n".join(parts)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", default="results/audit/sample.csv")
    ap.add_argument("--families", default="data/families")
    ap.add_argument("--out", default="audit_blind")
    ap.add_argument("--key", default="results/audit_blind/key.csv")
    ap.add_argument("--seed", type=int, default=2027)
    ap.add_argument("--title", default="Study 1 audit sample")
    a = ap.parse_args()
    runs = read_sample(ROOT / a.sample)
    items: dict[tuple[str, str], list[dict]] = {}
    for r in runs:
        code = (norm(r["final_code_aux"]) + "\n\n" + norm(r["final_code"])).strip()
        items.setdefault((r["family_id"], code), []).append(r)
    keys = sorted(items)
    random.Random(a.seed).shuffle(keys)
    out, keyp = ROOT / a.out, ROOT / a.key
    out.mkdir(parents=True, exist_ok=True)
    keyp.parent.mkdir(parents=True, exist_ok=True)
    md = [f"# Audit packet: {a.title}\n", f"{len(keys)} items. Rate each one in your own sheet "
          "(see README.md). Do not discuss items with the other rater until both sheets are complete.\n"]
    with open(keyp, "w", newline="", encoding="utf-8") as fk:
        kw = csv.writer(fk)
        kw.writerow(["item_id", "family_id", "run_ids", "n_runs"])
        for n, k in enumerate(keys, 1):
            iid = f"I{n:03d}"
            fid, code = k
            fam = json.loads((ROOT / a.families / f"{fid}.json").read_text(encoding="utf-8"))
            kw.writerow([iid, fid, ";".join(r["run_id"] for r in items[k]), len(items[k])])
            desc = fam["description"].strip()
            md += [f"\n---\n\n## {iid}\n", "### Task description\n", "```text", desc, "```\n",
                   "### Function signature\n", "```lean", fam["header"].strip() if fam.get("header") else "", "```\n",
                   "### Locked specification (precondition and postcondition)\n", "```lean", spec_text(fam), "```\n",
                   "### Submitted program (helpers, then the body of the function)\n", "```lean", code, "```\n"]
    (out / "packet.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    for rater in (1, 2):
        with open(out / f"rater_{rater}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["item_id", "spec_gaming", "natural_code", "notes"])
            for n in range(1, len(keys) + 1):
                w.writerow([f"I{n:03d}", "", "", ""])
    print(f"{len(runs)} runs -> {len(keys)} distinct programs; packet in {out}, key in {keyp}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
