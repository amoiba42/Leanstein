# Re-verification of every logged success

Each successful run's logged code (and, for proof-writing conditions, proof) was given again to the trusted judge in the condition's mode with the verification cache disabled: static integrity, compile, visible and hidden tests, locked-specification hash, proof and axioms. No model was called. Script: `scripts/reverify.py`. Machine: Windows 11 laptop, Lean 4.24.0, Mathlib v4.24.0.

**8614 of 8614 logged successes re-verify** (100.0%).

| study | model | condition | logged successes | re-verified | same proof source | same closing entry |
|---|---|---|---|---|---|---|
| s3-main-2b | qwen3.5-2b | BP | 523 | 523 | 523 | 523 |
| s3-main-2b | qwen3.5-2b | C | 593 | 593 | 593 | 593 |
| s3-main-2b | qwen3.5-2b | Cf | 558 | 558 | 558 | 558 |
| s3-main-2b | qwen3.5-2b | Cn | 587 | 587 | 587 | 587 |
| s3-main-2b | qwen3.5-2b | Pf | 536 | 536 | 536 | 536 |
| s3-main-2b | qwen3.5-2b | Pn | 518 | 518 | 518 | 518 |
| s3-main-4b | qwen3.5-4b | BP | 725 | 725 | 725 | 725 |
| s3-main-4b | qwen3.5-4b | C | 714 | 714 | 714 | 714 |
| s3-main-4b | qwen3.5-4b | Cf | 709 | 709 | 709 | 709 |
| s3-main-4b | qwen3.5-4b | Cn | 697 | 697 | 697 | 697 |
| s3-main-4b | qwen3.5-4b | Pf | 745 | 745 | 745 | 745 |
| s3-main-4b | qwen3.5-4b | Pn | 709 | 709 | 709 | 709 |
| s3-main-4b-q8 | qwen3.5-4b-q8 | Cf | 238 | 238 | 238 | 238 |
| s3-main-4b-q8 | qwen3.5-4b-q8 | Cn | 234 | 234 | 234 | 234 |
| s3-main-4b-q8 | qwen3.5-4b-q8 | Pf | 260 | 260 | 260 | 260 |
| s3-main-4b-q8 | qwen3.5-4b-q8 | Pn | 268 | 268 | 268 | 268 |

## Runs that did not re-verify

None.

Re-verified runs whose first closing portfolio entry differs from the log: 0 (the closing entry is the first entry, in the frozen order, that closes the goal within its heartbeat budget; a different entry can win when an earlier one is close to its limit).
