"""Score the blinded audit (two or more independent raters): per label, each rater's yes count, pairwise raw agreement
and Cohen's kappa, items on which all raters agree, and Fleiss' kappa; writes the disagreements for adjudication;
after adjudication, maps the consensus back to runs (via the key).

  python scripts/audit/score_blind.py                                   # sheets audit_blind/rater_*.csv
  python scripts/audit/score_blind.py --sheets a.csv,b.csv,c.csv        # explicit sheets, in rater order
  python scripts/audit/score_blind.py --consensus audit_blind/adjudication.csv   # after the raters agree

Writes <out>/agreement.md, disagreements.csv and (with --consensus) runs_verdicts.csv. Kappa is undefined when there
is no variance in the answers (every rater gives the same answer to every item); it is then reported as undefined,
with the raw agreement.
"""
from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LABELS = ("spec_gaming", "natural_code")


def load(p: Path) -> dict[str, dict]:
    rows = {r["item_id"]: r for r in csv.DictReader(open(p, encoding="utf-8-sig", newline=""))}
    bad = [(i, lab, r[lab]) for i, r in rows.items() for lab in LABELS
           if (r[lab] or "").strip().lower() not in ("yes", "no")]
    if bad:
        sys.exit(f"{p}: {len(bad)} cells are not yes/no, e.g. {bad[:5]}")
    return {i: {lab: r[lab].strip().lower() for lab in LABELS} | {"notes": r.get("notes") or ""} for i, r in rows.items()}


def kappa(a: list[str], b: list[str]) -> float | None:
    """Cohen's kappa for two raters."""
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(a) | set(b)) / (n * n)
    return None if pe == 1 else (po - pe) / (1 - pe)


def fleiss(ratings: list[list[str]]) -> float | None:
    """Fleiss' kappa; ratings[r][i] is rater r's answer on item i (every rater rates every item)."""
    m, n = len(ratings), len(ratings[0])
    cats = sorted({x for r in ratings for x in r})
    counts = [Counter(r[i] for r in ratings) for i in range(n)]
    p_bar = sum((sum(c[k] ** 2 for k in cats) - m) / (m * (m - 1)) for c in counts) / n
    pe = sum((sum(c[k] for c in counts) / (n * m)) ** 2 for k in cats)
    return None if pe == 1 else (p_bar - pe) / (1 - pe)


def _k(v: float | None) -> str:
    return "undefined (no variance)" if v is None else f"{v:.3f}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="audit_blind")
    ap.add_argument("--sheets", default="", help="comma-separated sheet paths, in rater order")
    ap.add_argument("--key", default="results/audit_blind/key.csv")
    ap.add_argument("--out", default="results/audit_blind")
    ap.add_argument("--consensus", default="")
    a = ap.parse_args()
    out = ROOT / a.out
    out.mkdir(parents=True, exist_ok=True)
    paths = [ROOT / s for s in a.sheets.split(",")] if a.sheets else sorted((ROOT / a.dir).glob("rater_*.csv"))
    if len(paths) < 2:
        sys.exit("need at least two rater sheets")
    R = [load(p) for p in paths]
    items = sorted(R[0])
    assert all(set(r) == set(items) for r in R), "the sheets list different items"
    m, n = len(R), len(items)
    names = [f"rater {k + 1}" for k in range(m)]
    lines = [f"# Blinded audit: agreement ({n} items, {m} independent raters)\n",
             "Sheets: " + ", ".join(f"{nm} = `{p.relative_to(ROOT).as_posix()}`" for nm, p in zip(names, paths)) + "\n",
             "| label | " + " | ".join(f"{nm} yes" for nm in names) + " | all agree | Fleiss' kappa |",
             "|---|" + "---|" * (m + 2)]
    pair_lines = ["\n## Pairwise\n", "| label | pair | agreement | Cohen's kappa |", "|---|---|---|---|"]
    dis = []
    for lab in LABELS:
        x = [[r[i][lab] for i in items] for r in R]
        allag = sum(len({x[k][j] for k in range(m)}) == 1 for j in range(n))
        lines.append(f"| {lab} | " + " | ".join(str(v.count("yes")) for v in x)
                     + f" | {allag}/{n} ({100 * allag / n:.1f}%) | {_k(fleiss(x))} |")
        for p, q in combinations(range(m), 2):
            ag = sum(u == v for u, v in zip(x[p], x[q]))
            pair_lines.append(f"| {lab} | {p + 1}-{q + 1} | {ag}/{n} ({100 * ag / n:.1f}%) | {_k(kappa(x[p], x[q]))} |")
        for j, i in enumerate(items):
            if len({x[k][j] for k in range(m)}) > 1:
                dis.append({"item_id": i, "label": lab,
                            **{f"rater_{k + 1}": x[k][j] for k in range(m)},
                            **{f"notes_{k + 1}": R[k][i]["notes"] for k in range(m)}})
    lines += pair_lines
    with open(out / "disagreements.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["item_id", "label", *[f"rater_{k + 1}" for k in range(m)],
                               *[f"notes_{k + 1}" for k in range(m)]])
        w.writeheader()
        w.writerows(dis)
    lines.append(f"\n{len(dis)} (item, label) pairs on which the raters do not all agree, in disagreements.csv.")
    if a.consensus:
        cons = load(ROOT / a.consensus)
        assert set(cons) == set(items), "consensus sheet must list every item"
        key = list(csv.DictReader(open(ROOT / a.key, encoding="utf-8", newline="")))
        runs = [{"run_id": rid, "item_id": k["item_id"], **{lab: cons[k["item_id"]][lab] for lab in LABELS}}
                for k in key for rid in k["run_ids"].split(";")]
        with open(out / "runs_verdicts.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, ["run_id", "item_id", *LABELS])
            w.writeheader()
            w.writerows(runs)
        lines += ["\n## Consensus", f"- items judged specification gaming: "
                  f"{sum(cons[i]['spec_gaming'] == 'yes' for i in items)} of {n} "
                  f"({sum(r['spec_gaming'] == 'yes' for r in runs)} of {len(runs)} runs)",
                  f"- items judged not natural code: {sum(cons[i]['natural_code'] == 'no' for i in items)} of "
                  f"{n} ({sum(r['natural_code'] == 'no' for r in runs)} of {len(runs)} runs)"]
    (out / "agreement.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
