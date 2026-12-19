# Study 5 analysis plan: the cascade (written and frozen before any study 5 run)

## Question

Studies 2 to 4 compare two fixed policies: the model writes only code (Cn, Cf; the portfolio proves it) or code and
proof (Pn, Pf; the portfolio first, else the model's proof). Code only is cheaper and holds when the model's own
proofs rarely succeed, while proof writing wins when they often do. Study 5 tests a third policy that needs no
pilot: the **cascade K**. K starts exactly as Cf. The first time an answer compiles and passes every test but the
portfolio cannot prove it, the feedback says so, shows the portfolio's stuck goal (as in every hint condition) and
asks for a proof (`prompts/feedback_cascade.txt`). From the next generation on, the run is exactly Pf. The switch
happens at most once, and the budget (8 generations, 48k tokens, 600 s of inference) is shared across both phases.

## Design

- Benchmark, families, splits, instances, bug pool, prompts, feedback, budget, decoding, judge, hints and portfolio:
  study 3's, byte-identical (`prereg5/study.yaml`). Code: study 3 and 4's code (hash bd9d6b0ebc49094e) plus K,
  which adds a condition and changes no other condition (`tests/test_cascade.py` checks that K is exactly Cf until
  the switch and exactly Pf after it).
- Models (Q4_K_M, the same GGUF files as study 3): Qwen3.5-2B, Qwen3.5-4B and Qwen3.5-9B (primary). These span the
  boundary: in study 3, code only was ahead for 2B (+1.4) and behind for 4B (-5.4) and 9B (-3.7, post hoc).
  Qwen3.5-35B-A3B with seed 11 is secondary and runs only if GPU memory allows. No pilot: the comparison cells
  already exist, and no parameter is tuned.
- Runs: condition K, main split (220 families, 454 instances), seeds 11, 23 and 37 (35B: seed 11), one job per
  (model, seed). 1,362 runs per primary model, 4,086 in total (plus 454 for 35B).
- Comparison runs: study 3's Cn, Cf, Pn and Pf runs of the same model, instances and seeds
  (`runs/s3-main-2b`, `runs/s3-main-4b`, `runs/s3-main-9b-a`, `runs/s3-main-9b-b`, `runs/s3-main-35b`). They were
  produced by the same code, weights and llama.cpp commit (162e2bb) on the same workstation; only the date differs.

## Measures

Family score: mean over seeds of "any instance of the family solved" (as studies 1 to 4). Code row = mean of Cn
and Cf, proof row = mean of Pn and Pf (as studies 2 to 4). Tokens per verified repair: total tokens over successful
runs, per family, as H2 in studies 2 to 4.

## Hypotheses (confirmatory), for each primary model

- **H5a (accuracy).** K is non-inferior to the proof row: K - proof row > -5 points. One-sided paired sign-flip
  permutation test on family scores (100,000 permutations), the code of studies 2 to 4
  (`prl.analysis.study2.noninferiority`), 90% family-cluster bootstrap CI (10,000 resamples).
- **H5b (cost).** K uses fewer tokens per verified repair than the proof row (ratio < 1). Family-bootstrap test of
  studies 2 to 4 (`prl.analysis.study2.cost_ratio_test`).

Holm correction over the six primary tests (3 models x 2), alpha = 0.05.

## Secondary (reported with CIs, two-sided, unadjusted)

- K - code row, K - Cf, K - Pf (family-level differences, 95% CIs, two-sided sign-flip p).
- Token ratio of K to the code row.
- How often K switches, and how K's successes split between the code phase and the proof phase, and between
  portfolio and model proofs.
- The 35B arm (seed 11, compared with study 3's seed-11 runs), if it runs.

## Deviations

Anything that differs from this plan is logged in `prereg5/deviations.md` with its reason, before the affected
runs where possible.

## Analysis script

`prereg5/analysis/analyze.py`, written with this plan and frozen with it, writes `results/study5/`.
