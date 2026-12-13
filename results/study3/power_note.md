# Study 3 pre-freeze power note

H1: non-inferiority of the code-only row to the code + proof row at a margin of 5 points; H2: lower tokens per verified repair. Each simulated at alpha/4 = 0.0125 (Bonferroni bound of Holm over 2 hypotheses x 2 primary models), 220 families, 500 simulated studies, bug kinds mutant,natural. `pilot` = pilot rows; `study1` = study 1 C vs BP as a proxy. H1 power is given at the observed difference, at 0 and at -2 points.

| source | model | source_families | observed_diff | n_main | alpha_per_test | margin | power_h1_observed | power_h1_zero | power_h1_minus2 | power_h2_observed |
|---|---|---|---|---|---|---|---|---|---|---|
| pilot | qwen3.5-2b | 19 | -0.053 | 220 | 0.013 | 0.050 | 0.008 | 0.662 | 0.276 | 1.000 |
| pilot | qwen3.5-4b | 19 | -0.053 | 220 | 0.013 | 0.050 | 0.016 | 0.484 | 0.178 | 1.000 |
