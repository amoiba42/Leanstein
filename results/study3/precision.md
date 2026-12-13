# Study 3 precision arm (Qwen3.5-4B, Q8_0 vs Q4_K_M, seed 11, main split, kinds mutant,natural)

Secondary, two-sided, unadjusted; 95% family-cluster bootstrap CI.

| cell | families | rate_q8 | rate_q4 | diff_q8_minus_q4 | ci95_lo | ci95_hi | p_two_sided |
|---|---|---|---|---|---|---|---|
| Cn | 220 | 0.523 | 0.514 | 0.009 | 0.000 | 0.023 | 0.500 |
| Cf | 220 | 0.532 | 0.523 | 0.009 | -0.014 | 0.032 | 0.688 |
| Pn | 220 | 0.668 | 0.550 | 0.118 | 0.068 | 0.173 | 0.000 |
| Pf | 220 | 0.618 | 0.582 | 0.036 | -0.014 | 0.086 | 0.216 |

## H1/H2 point estimates per precision

| precision | families | rate_code | rate_proof | diff_code_minus_proof | tps_code | tps_proof | ratio |
|---|---|---|---|---|---|---|---|
| q8 | 220 | 0.527 | 0.643 | -0.116 | 13555.371 | 20753.892 | 0.653 |
| q4 (seed 11) | 220 | 0.518 | 0.566 | -0.048 | 13162.528 | 22199.704 | 0.593 |
