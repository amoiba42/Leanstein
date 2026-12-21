# Study 6 analysis plan: natural bugs from new generators (written and frozen before any study 6 run)

## Why

Studies 1 to 5 draw most of their families' bugs from mutation operators. A model-free baseline that inverts
single mutations verifies 51.8% of VeriBench's main families and 17.0% of VERINA's, but only 2 of 53 and 0 of 33
families with a natural bug. Reviewers asked whether the paper's two findings hold on bugs that need a real repair:
(1) the model-proved-share rule (code only is non-inferior while the model's own proofs rarely succeed, and falls
behind once they often do), of which study 4 tested only the low-share half prospectively; and (2) the cascade K of
study 5, tested only on VeriBench's mixed pool. Study 6 tests both on new natural bugs, prospectively.

## Bugs (fixed before collection)

- Generators: four models that are not Qwen3.5 and are never repairers in study 6: Gemma-4-E4B-it,
  Phi-4-mini-instruct, DeepSeek-Prover-V2-7B and Goedel-Code-Prover-8B (Q4_K_M GGUF files of studies 2 to 4).
- Procedure: `prl bugs natural`, unchanged since study 1 (`prl/natural/collect.py`): zero-shot implementation with
  the `natural` prompt, 4 samples per generator per family (seeds 5000 to 5003), at most one kept per generator per
  family; kept if it passes the static scan, compiles, and fails at least one visible or hidden test. Only the main
  split's families are prompted (VeriBench: study 3's main split; VERINA: study 2's main split).
- Selection: one instance per family, drawn uniformly with `random.Random(f"6:{family_id}")` from the family's
  instances sorted by id (`analysis/select_natural.py`). The others are kept on disk with split "unselected" and never
  run. A benchmark's tests are confirmatory only if at least 60 of its main families receive a natural bug; otherwise
  that benchmark is reported as exploratory.
- The study 6 data folders contain only these instances; the mutants and earlier natural bugs are not run.

## Runs

- Cells Cn, Cf, Pn, Pf (studies 2 to 4) and the cascade K (study 5), all five in one job per (model, seed), so the
  cells share GPU load. Seeds 11, 23 and 37.
- Prompts, feedback, hints, portfolio, judge, budget (8 generations, 48k tokens, 1,536 tokens per completion) and
  decoding are study 5's, byte-identical. One change: the inference-time cap is lifted (`max_infer_s` 1,000,000),
  so that other users' load on the shared GPUs cannot stop a run (the 600 s cap stopped up to 47% of an arm's proof
  runs in study 2). Code: study 5's code folder (hash f86144b026ef5df3), unchanged.
- VeriBench arms: Qwen3.5-2B, Qwen3.5-4B, Qwen3.5-9B and Qwen3.5-4B at 8 bits (Q8_0) are primary.
  Qwen3.5-35B-A3B is conditional: it runs only if a device has the memory for it before 2027-01-04; if it runs, it is
  a primary arm; if not, that is logged in deviations.md.
- VERINA arms: Qwen3.5-2B and Qwen3.5-4B are primary. Qwen3.5-9B is secondary (it has no VERINA calibration share).
- Infrastructure errors are re-run and never charge the model. No interim analysis. No family is excluded.

## Step 1: predictions (before the freeze; `analysis/calibrate.py`; frozen as `predictions.json`)

The calibration share of an arm is study 4's model-proved share (successful Pn/Pf runs whose proof the model wrote,
over all successful Pn/Pf runs), measured on the existing main-split runs of the same model and benchmark, restricted
to natural-bug instances (study 3 on VeriBench; study 2 on VERINA). Study 4's rule, unchanged: fewer than 10
successes, no prediction; share < 1%, **NI** (the code row is non-inferior to the proof row at 5 points); share
≥ 5%, **BEHIND** (the code row is below the proof row); otherwise no prediction. These shares were computed before
this plan was written and determine which arms receive a prediction.

## Confirmatory tests

- **H6a (share rule)**, for each primary arm with a prediction on a confirmatory benchmark: NI, one-sided paired
  sign-flip of (code row + 0.05) against the proof row ("greater"); BEHIND, one-sided paired sign-flip of the code row
  against the proof row ("less"). Family scores (mean over seeds of "any instance solved"; one instance per family),
  100,000 permutations, seed 99, Holm over these arms, α = 0.05. Verdicts and the overall outcome (passes, fails,
  inconclusive) exactly as in study 4.
- **H6b (cascade)**, for each primary arm on a confirmatory benchmark: K is non-inferior to the proof row at 5 points
  (study 5's H5a test, `prl.analysis.study2.noninferiority`), Holm over these arms, α = 0.05.

## Secondary (CIs, unadjusted)

Token ratios (code row / proof row; K / proof row; K / code row) per verified repair; K − code row, K − Cf, K − Pf,
Cf − Cn, Pf − Pn; cell rates; the study 6 model-proved share next to the calibration share; K's switch rate and the
split of its successes between phases. Every logged success is re-verified by the trusted judge, as in studies 2 to 5.

## Deviations

Anything that differs from this plan is logged in `deviations.md` of the prereg folder, with its reason, before the
affected runs where possible. `prereg6/` (VeriBench) and `prereg6v/` (VERINA) carry this same plan.
