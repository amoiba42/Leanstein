# Format-loss re-check (exploratory, post-hoc)

Every logged attempt rejected ONLY for `import` lines was re-verified with those lines deleted (trusted judge, condition's mode, cache off, all other checks unchanged). A run counts as a forgiven success if it succeeded in the log or any such attempt now passes. The forgiven rate is an upper bound: an accepted attempt would have ended the run. Script: `scripts/format_recheck.py`, run on the IREL server (64-core CPU, Lean 4.24.0).

| study | model | condition | import-only attempts | pass after deleting imports | runs rescued | family rate, logged | family rate, forgiven (upper bound) |
|---|---|---|---|---|---|---|---|
| heldout | qwen3.5-2b | B | 141 | 1 | 0 | 1.4% | 1.4% |
| heldout | qwen3.5-2b | BP | 177 | 17 | 2 | 20.3% | 21.0% |
| heldout | qwen3.5-2b | C | 10 | 0 | 0 | 20.3% | 20.3% |
| heldout | qwen3.5-4b | B | 308 | 0 | 0 | 10.1% | 10.1% |
| heldout | qwen3.5-4b | BP | 329 | 2 | 0 | 29.7% | 29.7% |
| heldout | qwen3.5-4b | C | 9 | 0 | 0 | 29.7% | 29.7% |
| main | qwen3.5-2b | A | 328 | 1 | 1 | 2.8% | 3.1% |
| main | qwen3.5-2b | B | 440 | 0 | 0 | 2.2% | 2.2% |
| main | qwen3.5-2b | BP | 386 | 26 | 3 | 22.6% | 23.3% |
| main | qwen3.5-2b | C | 29 | 2 | 0 | 27.7% | 27.7% |
| main | qwen3.5-2b | Cplain | 39 | 2 | 0 | 28.9% | 28.9% |
| main | qwen3.5-4b | A | 752 | 16 | 9 | 20.8% | 22.3% |
| main | qwen3.5-4b | B | 726 | 8 | 1 | 17.6% | 17.9% |
| main | qwen3.5-4b | BP | 692 | 19 | 1 | 32.7% | 32.7% |
| main | qwen3.5-4b | C | 26 | 1 | 0 | 33.0% | 33.0% |
| main | qwen3.5-4b | Cplain | 14 | 0 | 0 | 32.7% | 32.7% |
| main-gemma | gemma-4-e4b-it | B | 7 | 0 | 0 | 1.9% | 1.9% |
| main-gemma | gemma-4-e4b-it | BP | 5 | 0 | 0 | 27.4% | 27.4% |
| main-gemma | gemma-4-e4b-it | C | 1 | 0 | 0 | 30.2% | 30.2% |

## C minus forgiven control (family-rate points)

| study | model | C | B logged → forgiven | C − B logged → forgiven | BP logged → forgiven | C − BP logged → forgiven |
|---|---|---|---|---|---|---|
| main | qwen3.5-2b | 27.7% | 2.2% → 2.2% | +25.5 → +25.5 | 22.6% → 23.3% | +5.0 → +4.4 |
| main | qwen3.5-4b | 33.0% | 17.6% → 17.9% | +15.4 → +15.1 | 32.7% → 32.7% | +0.3 → +0.3 |
| main-gemma | gemma-4-e4b-it | 30.2% | 1.9% → 1.9% | +28.3 → +28.3 | 27.4% → 27.4% | +2.8 → +2.8 |
| heldout | qwen3.5-2b | 20.3% | 1.4% → 1.4% | +18.8 → +18.8 | 20.3% → 21.0% | +0.0 → -0.7 |
| heldout | qwen3.5-4b | 29.7% | 10.1% → 10.1% | +19.6 → +19.6 | 29.7% → 29.7% | +0.0 → +0.0 |
