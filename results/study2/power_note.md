# Study 2 pre-freeze power note

H1: non-inferiority of the code-only row to the code + proof row at a margin of 5 points; H2: lower tokens per verified repair. Each simulated at alpha/4 = 0.0125 (Bonferroni bound of Holm over 2 hypotheses x 2 primary models), 106 families, 500 simulated studies. `pilot` = study 2 pilot rows; `study1` = study 1 C vs BP as a proxy. H1 power is given at the observed difference, at 0 and at -2 points.

| source | model | source_families | observed_diff | n_main | alpha_per_test | margin | power_h1_observed | power_h1_zero | power_h1_minus2 | power_h2_observed |
|---|---|---|---|---|---|---|---|---|---|---|
| pilot | qwen3.5-2b | 17 | 0.059 | 106 | 0.013 | 0.050 | 0.992 | 0.496 | 0.136 | 1.000 |
| pilot | qwen3.5-4b | 17 | 0.059 | 106 | 0.013 | 0.050 | 1.000 | 0.460 | 0.078 | 1.000 |
| study1 | qwen3.5-2b | 106 | 0.050 | 106 | 0.013 | 0.050 | 1.000 | 0.600 | 0.210 | 1.000 |
| study1 | qwen3.5-4b | 106 | 0.003 | 106 | 0.013 | 0.050 | 0.838 | 0.798 | 0.408 | 1.000 |
