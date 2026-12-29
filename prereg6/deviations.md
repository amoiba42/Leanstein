# Study 6 deviations log

Every departure from `analysis_plan.md` is recorded here with its date and reason, before the affected runs where
possible. `prereg6/deviations.md` and `prereg6v/deviations.md` are kept identical.

## Post hoc diagnostics after review (2026-12-29, exploratory)

Added after the results, in response to reviews; no run was added or changed. (1) `scripts/diagnostics/
study6_by_generator.py` splits the VeriBench arms by the model that wrote the bug (DeepSeek-Prover-V2-7B, 58
families, against the other three generators, 50 families) and reports code row - proof row and K - proof row with
90% family-bootstrap CIs. (2) `scripts/diagnostics/cascade_switch.py` compares K's runs that switched to the proof
prompt with Pf on the same instance and seed, given the generations K had left. Outputs:
`results/diagnostics/study6_by_generator.csv`, `results/diagnostics/cascade_switch.csv`.
