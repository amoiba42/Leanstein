# Exploratory equivalence check, C vs BP

90% family-cluster bootstrap CI of C - BP (10,000 resamples, seed 99). Equivalence at margin d holds when the whole 90% CI lies inside (-d, +d) (two one-sided tests at alpha 0.05). The margin was not pre-registered: this is exploratory and only informs the margin of the next study. Script: `scripts/equivalence_check.py`, run on the IREL server.

| study | model | families | C | BP | C - BP | 90% CI | smallest margin with equivalence | equivalent at 5 points? |
|---|---|---|---|---|---|---|---|---|
| main | qwen3.5-2b | 106 | 27.7% | 22.6% | +5.0 | [+1.9, +8.2] | 8.2 points | no |
| main | qwen3.5-4b | 106 | 33.0% | 32.7% | +0.3 | [-2.2, +2.8] | 2.8 points | yes |
| main-gemma | gemma-4-e4b-it | 106 | 30.2% | 27.4% | +2.8 | [-2.8, +8.5] | 8.5 points | no |
| heldout | qwen3.5-2b | 46 | 20.3% | 20.3% | +0.0 | [-3.6, +3.6] | 3.6 points | yes |
| heldout | qwen3.5-4b | 46 | 29.7% | 29.7% | -0.0 | [-3.6, +4.3] | 4.3 points | yes |
