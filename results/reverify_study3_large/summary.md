# Re-verification of every logged success

Each successful run's logged code (and, for proof-writing conditions, proof) was given again to the trusted judge in the condition's mode with the verification cache disabled: static integrity, compile, visible and hidden tests, locked-specification hash, proof and axioms. No model was called. Script: `scripts/reverify.py`. Machine: Windows 11 laptop, Lean 4.24.0, Mathlib v4.24.0.

**1127 of 1127 logged successes re-verify** (100.0%).

| study | model | condition | logged successes | re-verified | same proof source | same closing entry |
|---|---|---|---|---|---|---|
| s3-main-35b | qwen3.5-35b-a3b | Cf | 245 | 245 | 245 | 245 |
| s3-main-35b | qwen3.5-35b-a3b | Cn | 247 | 247 | 247 | 247 |
| s3-main-35b | qwen3.5-35b-a3b | Pf | 323 | 323 | 323 | 323 |
| s3-main-35b | qwen3.5-35b-a3b | Pn | 312 | 312 | 312 | 312 |

## Runs that did not re-verify

None.

Re-verified runs whose first closing portfolio entry differs from the log: 0 (the closing entry is the first entry, in the frozen order, that closes the goal within its heartbeat budget; a different entry can win when an earlier one is close to its limit).
