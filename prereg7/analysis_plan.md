# Study 7 analysis plan: reasoning on (written and frozen before any study 7 run)

## Why

Studies 1 to 6 disable the models' hidden reasoning and cap each completion at 1,536 tokens. The cap cut 5.4% of
proof-cell completions against 1.6% of code-cell completions, and reviewers asked whether the findings survive when
the model may reason before answering. Study 7 re-runs the cascade and its two reference cells with reasoning on.

## Design

- Benchmark, splits, instances (natural ∪ mutant), prompts, feedback, hints, portfolio and judge: study 3's,
  byte-identical (`prereg7/study.yaml`).
- Families: 60 of VeriBench's 220 main families with a bug, drawn with `random.Random(7).sample` from the sorted
  family ids (`analysis/subset.py`, run before the freeze; the list is frozen as `subset.txt`); all their instances.
- Models: Qwen3.5-4B and Qwen3.5-9B (the study 3 Q4_K_M files), served by the same llama.cpp commit with reasoning
  on and a reasoning budget of 3,072 tokens per generation (`--reasoning-budget 3072`, `enable_thinking: true`; the
  server ends the reasoning at the budget), under the keys `qwen3.5-4b-think` and `qwen3.5-9b-think`. Unbounded
  reasoning was tried once on one prompt before this plan: Qwen3.5-4B reasoned past 8,192 tokens (7 minutes) without
  answering, which would make the study infeasible on shared GPUs and is not a setting a practitioner would use.
- Cells: Cf (code only), Pf (code + proof, portfolio first) and the cascade K, in one job per model, seed 11.
- Budget: 8 generations, 100,000 tokens, 4,608 completion tokens per generation (up to 3,072 of reasoning, so the
  answer keeps the 1,536 tokens of studies 1 to 6); no inference-time cap. Reasoning text is never shown back to the model: the conversation history keeps each answer
  without its reasoning, and answers are extracted after removing it (as since study 1). A generation that leaves no
  answer within its 4,608 tokens is charged in full.
- Code: study 5's code plus the two client-side changes above (`prl/models/lmstudio.py`, `prl/conditions/protocols.py`);
  for models without reasoning they change nothing.

## Hypotheses (confirmatory), for each model

- **H7a.** K is non-inferior to Pf at 5 points: one-sided paired sign-flip of (K + 0.05) against Pf on family scores
  ("any instance solved", one seed), 100,000 permutations, seed 99, 90% family-bootstrap CI; Holm over the two models,
  α = 0.05.

## Secondary (CIs, unadjusted)

- Cf − Pf and K − Cf (95% CIs) and tokens per verified repair (K / Pf, Cf / Pf).
- The model-proved share of Pf's and K's successes, next to the reasoning-off share of study 3.
- The share of generations that hit the 4,608-token cap, per cell.
- Reasoning on against reasoning off on the same 60 families, instances and seed: Cf and Pf against study 3's seed-11
  runs, K against study 5's seed-11 runs (descriptive; those runs had the 600 s cap, which stopped at most 1.03% of
  any of their cells).
- Every logged success is re-verified by the trusted judge.

## Deviations

Logged in `prereg7/deviations.md` with their reason, before the affected runs where possible.
