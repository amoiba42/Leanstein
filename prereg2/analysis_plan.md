# Study 2 analysis plan (pre-registered; frozen with the rest of `prereg2/` by `prl freeze`)

Study 1 (`prereg/`) found that code only (C) beats code + proof (B) and ties with BP (the portfolio first, then the
model's proof). C and BP differ in four ways at once: (a) no proof is requested, (b) the prompt asks for
automation-friendly code, (c) feedback shows the portfolio's closest unsolved goal, (d) two answers per round.
Study 2 isolates (a) and (b) with (c) and (d) held equal.

## Design

| | neutral prompt | automation-friendly prompt |
|---|---|---|
| code only (portfolio proves) | `Cn` | `Cf` (prompt = study 1 `C.txt`) |
| code + proof (portfolio first, then the model's proof) | `Pn` (prompt = study 1 `BP.txt`) | `Pf` |

- All four cells: one answer per round; feedback = C's hint (`feedback_hint.txt` / `feedback_proof_hint.txt`); the
  code + proof cells also see up to three Lean errors of their own proof.
- Anchors, unchanged from study 1: `C` (pairs, C feedback) and `BP` (study 1 feedback).
- Exploratory: `Cr` = `Cf` plus "avoid recursion, prefer library functions". Never pooled with the 2x2 cells.
- Same tasks, splits, bugs, hidden tests, budget, decoding, judge and portfolio as study 1. The portfolio file is
  byte-identical to `prereg/portfolio.yaml` (a widened list proved 1 of 341 development programs:
  `results/portfolio_probe/`).
- One change for every condition: `import` lines are deleted before the static scan (`normalize_imports: true`),
  because study 1 rejected 11% to 17% of B and BP answers for them (they are harmless: Mathlib is already
  imported). Every other scan rule is unchanged. The number of deleted lines is logged per attempt.

## Data

- Confirmatory: `main` split, primary bug pool natural ∪ mutant (study 1's pre-registered fallback, same 106
  families), primary models Qwen3.5-2B and Qwen3.5-4B, seeds 11, 23, 37, conditions C, BP, Cn, Cf, Pn, Pf, Cr.
- Secondary model: Gemma-4-E4B, seed 11, conditions C, BP, Cn, Cf, Pn, Pf. Not in the Holm family.
- Unit: task family. Family score = mean over seeds of "any instance of the family solved" (study 1's).

## Confirmatory hypotheses (per primary model; Holm over the 4 tests)

- **H1 (non-inferiority, success).** Code-only row score = mean of the Cn and Cf family scores; code + proof row
  score = mean of Pn and Pf. H0: mean(code - proof) <= -0.05 (5 percentage points). Test: one-sided paired
  sign-flip permutation test of (code + 0.05) against proof (100,000 permutations, seed 99). Reported with the 90%
  and 95% family-cluster bootstrap CI of the difference (10,000 resamples, seed 99).
- **H2 (superiority, cost).** Tokens per verified repair = sum of run tokens (prompt + completion) / number of
  successful runs, both cells of a row pooled, primary pool, `main` split. H0: code / proof >= 1. Test: one-sided
  family-cluster bootstrap of the ratio (10,000 resamples, seed 99), p = (#{ratio* >= 1} + 1) / (B + 1).
- Holm-adjusted p < 0.05 rejects. Implementation: `prl/analysis/study2.py` (`analyze_study2`), driver
  `scripts/study2_analysis.py`.

## Secondary (two-sided, unadjusted, 95% family-cluster bootstrap CI, sign-flip p)

Prompt effect (Cf, Pf vs Cn, Pn) and within each row; interaction (Cf - Cn) - (Pf - Pn); pairs (C vs Cf);
stuck-goal feedback for a proof-writing model (Pn vs BP); study 1 anchor (C vs BP); Cf vs BP; exploratory Cr vs Cf.
Also reported: per-cell family rate, run success, tokens and inference time per run and per verified repair, and how
many verified repairs in Pn/Pf were proved by the model rather than the portfolio.

## Robustness and integrity (as study 1)

Every logged success is re-verified after the runs (trusted judge, cache off). A stratified 10% sample of
successes plus every flagged success is audited for specification gaming. The held-out split is not used by study 2.

## Power

`scripts/study2_power.py` simulates H1 (at the observed difference, 0 and -2 points) and H2 at alpha/4 with 106
families, from two sources: the study 2 pilot (pilot split, seed 11, both primary models) and study 1's C vs BP.
The note is `prereg2/power_note.json`. VERINA is fixed, so an underpowered H1 is recorded here before the freeze as
a limitation, not fixed by adding families.

## Stopping and exclusions

No interim analysis. Runs that end in an infrastructure error are re-run (the driver resumes); infrastructure
failures never charge the model's budget. No family or instance is excluded beyond study 1's list.
