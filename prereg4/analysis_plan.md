# Study 4 analysis plan: a prospective test of the model-proved-share rule

Frozen with the rest of `prereg4/` by `prl freeze` **before any study 4 run** (pilot included). The analysis code
is part of this folder (`prereg4/analysis/`), so it is frozen by the same digest.

## Question

Studies 2 and 3 (eight arms, two benchmarks) suggested, after the fact, a rule: writing only code and leaving the
proof to the frozen portfolio is the better default while a model's own proofs rarely succeed, and it falls behind
once they do. The quantity is the **model-proved share**: among the successful runs of the code + proof cells
(Pn, Pf), the fraction whose proof the model wrote rather than the portfolio (`proof_source == "model"`). Study 4
tests this rule prospectively: the share is measured on a pilot, a prediction is fixed from it, and the
prediction is then tested on separate confirmatory runs.

## Arms

Three model families that studies 2 and 3 did not run on VeriBench, each at 4 bits (Q4_K_M), served by llama.cpp
at commit 162e2bb with the same settings as studies 2 and 3:

| key | model | file | SHA-256 |
|---|---|---|---|
| `gemma-4-e4b-it` | Gemma-4-E4B-it (Google; study 2's secondary model, never run on VeriBench) | `unsloth/gemma-4-E4B-it-GGUF/gemma-4-E4B-it-Q4_K_M.gguf` | `85a896a047553e842f25297ee5b031d64ff30147d9c4af17b1e4b394cd1fab87` |
| `phi-4-mini-instruct` | Phi-4-mini-instruct (Microsoft, 3.8B) | `lmstudio-community/Phi-4-mini-instruct-GGUF/Phi-4-mini-instruct-Q4_K_M.gguf` | `3c4d3cbdf3006d81444f6c7a5a56eb93d8e0f0e2ba5963b8ab62f9fd42604233` |
| `deepseek-prover-v2-7b` | DeepSeek-Prover-V2-7B (DeepSeek; a Lean 4 prover) | `unsloth/DeepSeek-Prover-V2-7B-GGUF/DeepSeek-Prover-V2-7B-Q4_K_M.gguf` | `1f6039c37ea4197436b3f4fa707afbb83a285c9173a60583e5df063ba432b2d9` |

The arms were chosen before any study 4 data, for family diversity: two general instruction models and one model
trained to write Lean proofs, so that both predictions of the rule can occur. No arm is added or removed after the
freeze; an arm whose model cannot be served is reported as such.

## Unchanged from study 3

Benchmark (VeriBench v1.3 conversion), families, splits (pilot 20 families, main 220 confirmatory families),
instances, bug pool (natural ∪ mutant, decided in study 3), prompts (byte-identical copies), feedback, budget,
decoding, judge, hints, portfolio, and the code (`prl/` and `scripts/` byte-identical to study 3's frozen folder,
code hash bd9d6b0ebc49094e). Unit: task family; a family's score is the mean over seeds of "any instance of the
family solved". Code-only row = mean of the Cn and Cf family scores; code + proof row = mean of Pn and Pf.

## Step 1: pilot

Every arm runs Cn, Cf, Pn and Pf on the pilot split with seeds 11, 23 and 37. The pilot is used only for the
prediction; it is never part of a confirmatory test.

## Step 2: prediction (mechanical; `prereg4/analysis/predict.py`)

For each arm, from the pilot: `n` = successful Pn and Pf runs, `k` = those with `proof_source == "model"`,
`s = k / n`.

- `n < 10`: **no prediction** (too little pilot evidence).
- `s < 0.01`: prediction **NI**: the code-only row is non-inferior to the code + proof row at the 5-point margin.
- `s ≥ 0.05`: prediction **BEHIND**: the code-only row is below the code + proof row.
- otherwise (`0.01 ≤ s < 0.05`): **no prediction**.

The script writes `results/study4/predictions.json` and `predictions.md`. Both are committed and pushed to the
project's GitHub repository, and their SHA-256 recorded in `prereg4/deviations.md`, **before any main run
starts**. Every arm then runs the main split, whatever its prediction.

## Step 3: confirmatory runs

Every arm runs Cn, Cf, Pn and Pf on the main split (220 families) with seeds 11, 23 and 37.

## Confirmatory tests (`prereg4/analysis/analyze.py`; one test per arm with a prediction; Holm over them)

- **NI arm.** H0: mean(code − proof) ≤ −0.05. One-sided paired sign-flip permutation test of (code + 0.05)
  against proof (alternative "greater"), exactly as H1 in studies 2 and 3.
- **BEHIND arm.** H0: mean(code − proof) ≥ 0. One-sided paired sign-flip permutation test of code against proof
  (alternative "less").
- 100,000 permutations, seed 99; α = 0.05; Holm over the arms that received a prediction.

Per arm the verdict is:

- **confirmed**: Holm-adjusted p < 0.05;
- **contradicted**: the 90% family-bootstrap CI of code − proof lies entirely on the wrong side: for NI, its
  upper bound is below −0.05; for BEHIND, its lower bound is above 0;
- **not confirmed**: otherwise.

The rule **passes** study 4 if every prediction made is confirmed, and **fails** if any prediction is
contradicted. Any other outcome is reported as inconclusive. If no arm receives a prediction, the rule is
reported as untested. All three outcomes are reported in the paper.

## Secondary (not in the Holm family)

- Per arm: the code − proof difference with 90% and 95% CIs, the token ratio per verified repair (H2 of studies 2
  and 3, with its bootstrap CI), and each cell's family rate.
- The model-proved share on the main runs, next to the pilot share.
- Study 2's prompt contrasts (Cf − Cn, Pf − Pn, interaction).
- Re-verification of every logged main-run success by the trusted judge, as in studies 2 and 3.

## Stopping, exclusions, infrastructure

- No interim analysis of the main runs.
- Infrastructure errors (server down, model not loaded, cache races) are re-run and never charge the model.
- No family is excluded.
- Other users' jobs share the GPUs. Lanes wait for free memory on the allowed devices (GPU 0, or either of GPU 1's
  two 2g.48gb slices) and may use fewer parallel requests; this changes speed only, not budget or decoding.
