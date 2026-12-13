# Study 3_large analysis (main split, 1816 runs)

Study dirs: `runs/s3-main-35b`. Margin 5 points. Bug kinds: mutant, natural.

## Confirmatory

| model | primary | families | rate_code | rate_proof | margin | diff | ci90_lo | ci90_hi | ci95_lo | ci95_hi | p_noninf | tps_code | tps_proof | ratio | ratio_ci95_lo | ratio_ci95_hi | p_cost | succ_code | succ_proof | p_noninf_holm | p_cost_holm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen3.5-35b-a3b | False | 220 | 0.539 | 0.784 | 0.050 | -0.245 | -0.291 | -0.202 | -0.300 | -0.193 | 1.000 | 10946.726 | 10937.518 | 1.001 | 0.890 | 1.136 | 0.515 | 492 | 635 |  |  |

## Secondary

| model | comparison | families | rate_x | rate_y | diff | ci95_lo | ci95_hi | p_two_sided |
|---|---|---|---|---|---|---|---|---|
| qwen3.5-35b-a3b | prompt: friendly - neutral | 220 | 0.661 | 0.661 | 0.000 | -0.025 | 0.023 | 1.000 |
| qwen3.5-35b-a3b | prompt, code only: Cf - Cn | 220 | 0.536 | 0.541 | -0.005 | -0.014 | 0.000 | 1.000 |
| qwen3.5-35b-a3b | prompt, code + proof: Pf - Pn | 220 | 0.786 | 0.782 | 0.005 | -0.041 | 0.050 | 1.000 |
| qwen3.5-35b-a3b | interaction: (Cf-Cn) - (Pf-Pn) | 220 | -0.005 | 0.005 | -0.009 | -0.059 | 0.036 | 0.851 |

## Cells

| model | condition | families | family_rate | runs | run_success | tokens_per_run | tokens_per_success | infer_s_per_run | proved_by_model | successes |
|---|---|---|---|---|---|---|---|---|---|---|
| qwen3.5-35b-a3b | Cf | 220 | 0.536 | 454 | 0.540 | 6079.628 | 11265.922 | 52.895 | 0 | 245 |
| qwen3.5-35b-a3b | Cn | 220 | 0.541 | 454 | 0.544 | 5783.344 | 10630.113 | 59.781 | 0 | 247 |
| qwen3.5-35b-a3b | Pf | 220 | 0.786 | 454 | 0.711 | 7730.139 | 10865.272 | 51.329 | 84 | 323 |
| qwen3.5-35b-a3b | Pn | 220 | 0.782 | 454 | 0.687 | 7567.932 | 11012.311 | 77.236 | 74 | 312 |
