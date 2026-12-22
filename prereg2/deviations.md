# Study 2: pre-freeze decisions and deviations

Like `prereg/deviations.md` for study 1, this file is excluded from the freeze hash. Pre-freeze decisions are
logged here with their reason; after `prl freeze` (with `PRL_PREREG=prereg2`), any change to `prereg2/` is a
deviation and is recorded with date, reason and impact.

## Disclosure: what the team knew before designing study 2

Study 2 was designed after study 1 was complete and analysed. Its hypotheses are motivated by study 1's results
(C beats B; C ties with BP; the model's proofs make 2 of 456 BP successes). The exploratory equivalence check
(`results/equivalence_check.md`), the format-loss re-check (`results/format_recheck/summary.md`) and the portfolio
probe (`results/portfolio_probe/`) were run on study 1 logs before the study 2 design was fixed. Study 2 uses the
same `main` split and families as study 1, so it is a new experiment on the same tasks, not a fresh-sample
replication; this is stated in the paper.

## Pre-freeze decisions (2026-12-09 to 2026-12-10)

| File | Decision | Reason |
|---|---|---|
| `study.yaml: conditions`, `prompts/Cn,Cf,Pn,Pf.txt`, `prompts/feedback_proof_hint.txt` | 2x2 {code only, code + proof} x {neutral, automation-friendly}; one answer per round; C's hint in every cell; proof cells also see their proof errors. `Cf.txt` = study 1 `C.txt`, `Pn.txt` = study 1 `BP.txt` (byte-identical) | Separates "no proof requested" from "prompt wording" with feedback and sampling held equal |
| `study.yaml: conditions` (C, BP) | Study 1 conditions re-run unchanged as anchors | Links the cells to study 1 (pairs: C vs Cf; stuck-goal feedback: Pn vs BP) |
| `study.yaml: exploratory_conditions`, `prompts/Cr.txt` | Exploratory Cr = Cf + "avoid recursion, prefer library functions" | Study 1: portfolio proves 0 of 101 recursive references |
| `study.yaml: normalize_imports` | Delete `import` lines before the static scan, for every condition; count logged per attempt | Study 1 rejected 11% to 17% of B/BP answers for them; the re-check showed they do not explain B's deficit, but they are harmless and waste attempts |
| `portfolio.yaml` | Byte-identical to `prereg/portfolio.yaml` (sha256 fc35a1a0...). A widened v3 (24 recipes) was measured on the development pool (pilot and held-out logs) and rejected: 1 of 341 more programs proved, 1.7x Lean time | Keeps study 2 comparable with study 1; no tuning on `main` |
| `study.yaml: analysis.study2.margin` | H1 non-inferiority margin 5 points | Exploratory 90% CIs of C - BP in study 1 lie within 3.6 points below zero |
| `analysis_plan.md` | H1 (non-inferiority, success) and H2 (cost), Holm over 2 x 2 primary-model tests; secondary comparisons two-sided | Written before any study 2 `main` run |
| execution | Runs in `/scratch/inesh/pig_study2` on IREL (same slice, host, llama.cpp build and model files as study 1), with its own `runs/` and `cache/`; the study 1 checkout is read only | One environment for both studies; study 1 logs untouched |
| execution | Two lanes on the slice: lane A Qwen3.5-2B then Gemma, lane B Qwen3.5-4B, each in its own study folder, 12 concurrent requests each (as study 1) | Same operating point as study 1 |

## Known differences from study 1's execution (disclosed before the freeze)

- **Shared slice.** During study 1 our MIG slice ran only our two lanes. During study 2 the team's other GPU jobs
  share the slice (other processes held 27 to 33 GB of its 48 GB when the pilot started). Verdicts and token
  counts do not depend on this; inference seconds per run may be higher than in study 1 and are not compared
  across studies. H2 is defined on tokens, not time.
- **Energy.** As in study 1 (D-1), the NVML counter read by the driver belongs to another physical GPU; the energy
  lines in the driver log are not used.

## Pilot

The pilot (`runs/s2-pilot-2b`, `runs/s2-pilot-4b`: pilot split, seed 11, conditions C, BP, Cn, Cf, Pn, Pf, Cr,
both primary models) is a calibration on its own split and is never pooled with the study. Decisions taken from it
are recorded below before the freeze.

Decided on 2026-12-10, while the pilot was running and before any pilot result was looked at, so that the
pipeline (pilot -> power note -> freeze -> main runs) can run unattended on IREL (`jobs/after_pilot.sh`):

| Decision | Reason |
|---|---|
| Seeds stay 11, 23, 37 whatever the power note says | Same as study 1; VERINA's family count is fixed; low power is reported as a limitation, not fixed after seeing the pilot |
| Cr runs on both primary models (3 seeds); Gemma runs C, BP, Cn, Cf, Pn, Pf with seed 11 | Compute fits (study 1 ran 12,249 runs in 14.7 h) |
| The freeze is taken automatically after the power note is written; no prereg2 file is edited between the pilot and the freeze | Removes any chance of tuning on the pilot |
| The pilot summary (`results/study2_pilot/`) is calibration only and is never pooled with the study | As study 1 |

## Post-hoc check: the 600 s inference cap (2026-12-18, exploratory)

Logged before any of its runs. A log audit (`scripts/log_audit.py`, `scripts/reviewer_checks.py`) found that the
600 s inference cap, whose wall-clock time depends on other users' jobs on the shared GPUs, stopped 282 of study 2's
Qwen3.5-4B runs (81 in Pn and Pf, 4 in Cn and Cf, the rest in the anchors and Cr) and 234 of Gemma-4-E4B's (217 in
Pn and Pf). To measure what the cap cost each cell, the four 2x2 cells are re-run with the cap lifted
(`budget.max_infer_s` 600 -> 1000000, so only the 8 generations and 48k tokens bind), everything else unchanged:
study 2's code, data, prompts, portfolio and judge byte for byte (copied from the frozen study 2 folder into
`/scratch/inesh/pig_s2nt`, `scripts/irel/study2_notime/`), Qwen3.5-4B with seeds 11, 23 and 37 and Gemma-4-E4B with
seed 11, main split. The runs carry `prereg=unfrozen` because the copied configuration differs from the frozen one in
that value. They are exploratory, never replace the confirmatory runs, and are reported as a sensitivity check.

## Post-hoc check: the 1,536-token completion cap (2026-12-22, exploratory)

Logged before any of its runs, in response to a review comment. The per-generation cap of 1,536 completion tokens
cut 15.6% of Qwen3.5-4B's proof-cell completions on VERINA against 2.8% of its code-cell ones
(`results/review3/caps/`), so it could handicap proof writing. To measure this, study 2's four 2x2 cells are re-run
for Qwen3.5-4B (seeds 11, 23, 37, main split) with `budget.max_completion_tokens` 1536 -> 4096 in every cell. The
base is the no-time-cap re-run above (`budget.max_infer_s` 1000000), so the only difference from those runs is the
completion cap; the 8 generations and the 48k-token budget per run are unchanged. Because a longer completion needs
more context, the copied harness loads the model with 16,384 tokens of context per parallel slot instead of 8,192
(`prl/models/lmstudio.py`, `ensure_loaded` default); context size does not change sampling. Code, data, prompts,
portfolio and judge are otherwise byte for byte those of `/scratch/inesh/pig_s2nt` (copied to `/data/inesh_s2tok`,
`scripts/irel/study2_tokcap/`). The runs carry `prereg=unfrozen`, are exploratory, never replace the confirmatory
runs, and are compared with the no-time-cap re-run of the same cells, seeds and families (H1 at the 5-point margin,
token ratio as H2), reporting how many runs the 48k-token budget stopped.
