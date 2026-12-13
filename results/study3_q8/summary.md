# Study 3_q8 analysis (main split, 1816 runs)

Study dirs: `runs/s3-main-4b-q8`. Margin 5 points. Bug kinds: mutant, natural.

## Confirmatory

| model | primary | families | rate_code | rate_proof | margin | diff | ci90_lo | ci90_hi | ci95_lo | ci95_hi | p_noninf | tps_code | tps_proof | ratio | ratio_ci95_lo | ratio_ci95_hi | p_cost | succ_code | succ_proof | p_noninf_holm | p_cost_holm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen3.5-4b-q8 | False | 220 | 0.527 | 0.643 | 0.050 | -0.116 | -0.150 | -0.084 | -0.157 | -0.077 | 1.000 | 13555.371 | 20753.892 | 0.653 | 0.606 | 0.706 | 0.000 | 472 | 528 |  |  |

## Secondary

| model | comparison | families | rate_x | rate_y | diff | ci95_lo | ci95_hi | p_two_sided |
|---|---|---|---|---|---|---|---|---|
| qwen3.5-4b-q8 | prompt: friendly - neutral | 220 | 0.575 | 0.595 | -0.020 | -0.050 | 0.009 | 0.221 |
| qwen3.5-4b-q8 | prompt, code only: Cf - Cn | 220 | 0.532 | 0.523 | 0.009 | -0.014 | 0.036 | 0.727 |
| qwen3.5-4b-q8 | prompt, code + proof: Pf - Pn | 220 | 0.618 | 0.668 | -0.050 | -0.105 | 0.005 | 0.098 |
| qwen3.5-4b-q8 | interaction: (Cf-Cn) - (Pf-Pn) | 220 | 0.009 | -0.050 | 0.059 | 0.000 | 0.118 | 0.079 |

## Cells

| model | condition | families | family_rate | runs | run_success | tokens_per_run | tokens_per_success | infer_s_per_run | proved_by_model | successes |
|---|---|---|---|---|---|---|---|---|---|---|
| qwen3.5-4b-q8 | Cf | 220 | 0.532 | 454 | 0.524 | 7334.024 | 13990.113 | 46.085 | 0 | 238 |
| qwen3.5-4b-q8 | Cn | 220 | 0.523 | 454 | 0.515 | 6758.784 | 13113.197 | 40.736 | 0 | 234 |
| qwen3.5-4b-q8 | Pf | 220 | 0.618 | 454 | 0.573 | 12023.456 | 20994.804 | 129.700 | 27 | 260 |
| qwen3.5-4b-q8 | Pn | 220 | 0.668 | 454 | 0.590 | 12113.229 | 20520.172 | 130.943 | 43 | 268 |
