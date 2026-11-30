# 0015. Audit of verified repairs

## Status
Accepted

## Context
A verified repair can still be unnatural code, for example code that restates the postcondition or carries dead
code, and the spec-copying flags may be too coarse.

## Decision
Sample 10% of verified repairs, stratified by condition, plus every success that carries a flag (ADR 0007), and
check each against the family's postcondition and description (`prl audit`; results in `results/audit/`). The
audit of 333 sampled `main` successes had three steps: an automated pre-screen, then a review of every row by five
independent AI reviewers on 2026-11-30, then verification of every row by a team member (D-3 and D-8 in
`prereg/deviations.md`).
Flags never change a result.

## Consequences
- The audit found no specification gaming and 85 correct but unnatural runs (19 families), including the 27 the
  pre-screen had flagged.
- The `copies_postcond` threshold (0.35) fires on correct restatements of executable postconditions, so it cannot
  separate copying from implementing on VERINA; this is reported as a limitation.
- The human verified AI-drafted verdicts, which can anchor the reviewer, so this is not an independent blind human
  audit; this is stated as a limitation.
