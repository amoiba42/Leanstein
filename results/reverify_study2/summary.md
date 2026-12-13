# Re-verification of every logged success

Each successful run's logged code (and, for proof-writing conditions, proof) was given again to the trusted judge in the condition's mode with the verification cache disabled: static integrity, compile, visible and hidden tests, locked-specification hash, proof and axioms. No model was called. Script: `scripts/reverify.py`. Machine: Windows 11 laptop, Lean 4.24.0, Mathlib v4.24.0.

**2611 of 2611 logged successes re-verify** (100.0%).

| study | model | condition | logged successes | re-verified | same proof source | same closing entry |
|---|---|---|---|---|---|---|
| s2-main-2b | qwen3.5-2b | BP | 126 | 126 | 126 | 126 |
| s2-main-2b | qwen3.5-2b | C | 155 | 155 | 155 | 155 |
| s2-main-2b | qwen3.5-2b | Cf | 131 | 131 | 131 | 131 |
| s2-main-2b | qwen3.5-2b | Cn | 131 | 131 | 131 | 131 |
| s2-main-2b | qwen3.5-2b | Cr | 148 | 148 | 148 | 148 |
| s2-main-2b | qwen3.5-2b | Pf | 122 | 122 | 122 | 122 |
| s2-main-2b | qwen3.5-2b | Pn | 113 | 113 | 113 | 113 |
| s2-main-4b | qwen3.5-4b | BP | 184 | 184 | 184 | 184 |
| s2-main-4b | qwen3.5-4b | C | 189 | 189 | 189 | 189 |
| s2-main-4b | qwen3.5-4b | Cf | 189 | 189 | 189 | 189 |
| s2-main-4b | qwen3.5-4b | Cn | 197 | 197 | 197 | 197 |
| s2-main-4b | qwen3.5-4b | Cr | 206 | 206 | 206 | 206 |
| s2-main-4b | qwen3.5-4b | Pf | 182 | 182 | 182 | 182 |
| s2-main-4b | qwen3.5-4b | Pn | 182 | 182 | 182 | 182 |
| s2-main-gemma | gemma-4-e4b-it | BP | 57 | 57 | 57 | 57 |
| s2-main-gemma | gemma-4-e4b-it | C | 57 | 57 | 57 | 57 |
| s2-main-gemma | gemma-4-e4b-it | Cf | 64 | 64 | 64 | 64 |
| s2-main-gemma | gemma-4-e4b-it | Cn | 66 | 66 | 66 | 66 |
| s2-main-gemma | gemma-4-e4b-it | Pf | 55 | 55 | 55 | 55 |
| s2-main-gemma | gemma-4-e4b-it | Pn | 57 | 57 | 57 | 57 |

## Runs that did not re-verify

None.

Re-verified runs whose first closing portfolio entry differs from the log: 0 (the closing entry is the first entry, in the frozen order, that closes the goal within its heartbeat budget; a different entry can win when an earlier one is close to its limit).
